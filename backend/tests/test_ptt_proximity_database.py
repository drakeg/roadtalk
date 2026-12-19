import asyncio
import os
import uuid
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from typing import Any, cast

import pytest
from geoalchemy2 import WKTElement
from geoalchemy2.elements import WKBElement
from sqlalchemy import delete, func, select, text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.channels.constants import GENERAL_CHANNEL_ID, RV_CHANNEL_ID
from app.channels.service import create_private_channel, join_private_channel, select_channel
from app.config import Settings
from app.db.models import (
    Account,
    ChannelSelection,
    CurrentLocation,
    Device,
    LocationConsentEvent,
    MediaGrant,
    Session,
)
from app.ptt.provider import FakeMediaProvider, ProviderTrackState
from app.ptt.proximity import find_eligible_receive_grants, proximity_policy_from_settings
from app.ptt.service import (
    GrantError,
    create_receive_grant,
    create_transmit_grant,
    publish_transmit_track,
    release_transmit_grant,
)


@pytest.mark.skipif(
    os.getenv("ROADTALK_RUN_DATABASE_TESTS") != "1",
    reason="Set ROADTALK_RUN_DATABASE_TESTS=1 against a migrated disposable database.",
)
def test_proximity_query_enforces_complete_private_receiver_matrix() -> None:
    asyncio.run(_receiver_matrix())


async def _receiver_matrix() -> None:
    settings = Settings(environment="test")
    engine = create_async_engine(settings.database_url.get_secret_value())
    factory = async_sessionmaker(engine, expire_on_commit=False)
    now = datetime.now(UTC)
    account_ids: list[uuid.UUID] = []

    try:
        async with factory() as db:
            sender_account, sender_device, _ = await _add_participant(
                db,
                now=now,
                longitude=0,
                latitude=0,
                receive=False,
            )
            account_ids.append(sender_account)
            eligible: set[uuid.UUID] = set()

            for longitude in (0.001, -0.008):
                account_id, _, grant_id = await _add_participant(
                    db, now=now, longitude=longitude, latitude=0
                )
                account_ids.append(account_id)
                assert grant_id is not None
                eligible.add(grant_id)

            variants: tuple[dict[str, Any], ...] = (
                {"longitude": 0.02},
                {"longitude": 0.002, "location_expires_at": now + timedelta(seconds=29)},
                {"longitude": 0.002, "accuracy": 101.0},
                {"longitude": 0.002, "quality": "degraded"},
                {"longitude": 0.002, "consent": "revoked"},
                {"longitude": 0.002, "grant_expires_at": now + timedelta(seconds=29)},
                {"longitude": 0.002, "room_ref": "rm_wrong_opaque_room"},
                {"longitude": 0.002, "account_status": "disabled"},
                {"longitude": 0.002, "session_revoked": True},
                {"longitude": 0.002, "cross_device_location": True},
                {"longitude": 0.002, "selected_channel_id": RV_CHANNEL_ID},
            )
            for variant in variants:
                account_id, _, _ = await _add_participant(
                    db,
                    now=now,
                    latitude=0,
                    **variant,
                )
                account_ids.append(account_id)
            await db.commit()

            found = await find_eligible_receive_grants(
                db,
                sender_account_id=sender_account,
                sender_device_id=sender_device,
                policy=replace(
                    proximity_policy_from_settings(settings),
                    radius_m=1_000,
                ),
                now=now,
            )

            assert {item.receive_grant_id for item in found} == eligible
            assert all(item.account_id != sender_account for item in found)

            # The fixture is intentionally tiny, so PostgreSQL may rationally choose
            # a sequential scan even when the GiST index is valid. Disable sequential
            # scans only for this EXPLAIN probe so the test verifies index usability
            # rather than depending on cost estimates that vary by runner/database.
            await db.execute(text("SET LOCAL enable_seqscan = off"))
            plan = await db.execute(
                text(
                    "EXPLAIN (COSTS OFF) SELECT g.id FROM media_grant g "
                    "JOIN current_location c ON c.account_id = g.account_id "
                    "AND c.source_device_id = g.device_id "
                    "WHERE g.grant_kind = 'receive' AND g.revoked_at IS NULL "
                    "AND ST_DWithin(c.position, "
                    "ST_GeogFromText('SRID=4326;POINT(0 0)'), 1000)"
                )
            )
            encoded_plan = " ".join(str(row[0]) for row in plan).lower()
            assert "st_dwithin" in encoded_plan
            assert "ix_current_location_position" in encoded_plan
    finally:
        async with factory() as db:
            await db.execute(delete(Account).where(Account.id.in_(account_ids)))
            await db.commit()
        await engine.dispose()


@pytest.mark.skipif(
    os.getenv("ROADTALK_RUN_DATABASE_TESTS") != "1",
    reason="Set ROADTALK_RUN_DATABASE_TESTS=1 against a migrated disposable database.",
)
def test_proximity_boundary_high_latitude_and_antimeridian_are_inclusive() -> None:
    asyncio.run(_geodesic_boundaries())


async def _geodesic_boundaries() -> None:
    settings = Settings(environment="test")
    engine = create_async_engine(settings.database_url.get_secret_value())
    factory = async_sessionmaker(engine, expire_on_commit=False)
    now = datetime.now(UTC)
    account_ids: list[uuid.UUID] = []

    try:
        async with factory() as db:
            sender_account, sender_device, _ = await _add_participant(
                db, now=now, longitude=179.999, latitude=80, receive=False
            )
            account_ids.append(sender_account)
            antimeridian_account, _, antimeridian_grant = await _add_participant(
                db, now=now, longitude=-179.999, latitude=80
            )
            account_ids.append(antimeridian_account)
            high_latitude_account, _, high_latitude_grant = await _add_participant(
                db, now=now, longitude=179.999, latitude=80.003
            )
            account_ids.append(high_latitude_account)
            await db.commit()

            distance = await db.scalar(
                select(
                    func.ST_Distance(
                        CurrentLocation.position,
                        func.ST_GeogFromText("SRID=4326;POINT(179.999 80)"),
                    )
                ).where(CurrentLocation.account_id == high_latitude_account)
            )
            assert distance is not None
            found = await find_eligible_receive_grants(
                db,
                sender_account_id=sender_account,
                sender_device_id=sender_device,
                policy=replace(
                    proximity_policy_from_settings(settings),
                    # Preserve the inclusive boundary after the database distance
                    # makes a binary-float round trip through the test process.
                    radius_m=float(distance) + 1e-6,
                ),
                now=now,
            )

            found_ids = {item.receive_grant_id for item in found}
            assert antimeridian_grant in found_ids
            assert high_latitude_grant in found_ids
    finally:
        async with factory() as db:
            await db.execute(delete(Account).where(Account.id.in_(account_ids)))
            await db.commit()
        await engine.dispose()


@pytest.mark.skipif(
    os.getenv("ROADTALK_RUN_DATABASE_TESTS") != "1",
    reason="Set ROADTALK_RUN_DATABASE_TESTS=1 against a migrated disposable database.",
)
def test_transmit_authorization_rechecks_a_nonempty_nearby_audience() -> None:
    asyncio.run(_transmit_authorization_rechecks_audience())


async def _transmit_authorization_rechecks_audience() -> None:
    settings = Settings(environment="test")
    engine = create_async_engine(settings.database_url.get_secret_value())
    factory = async_sessionmaker(engine, expire_on_commit=False)
    now = datetime.now(UTC)
    account_ids: list[uuid.UUID] = []
    provider = FakeMediaProvider(now=lambda: now)

    try:
        async with factory() as db:
            sender_account, sender_device, sender_receive = await _add_participant(
                db,
                now=now,
                longitude=0,
                latitude=0,
            )
            account_ids.append(sender_account)
            assert sender_receive is not None
            await db.commit()

            with pytest.raises(GrantError) as empty:
                await create_transmit_grant(
                    db,
                    account_id=sender_account,
                    device_id=sender_device,
                    receive_grant_id=sender_receive,
                    idempotency_key="proximity-empty-audience-0001",
                    settings=settings,
                    provider=provider,
                    now=now,
                )
            assert empty.value.code == "PTT_NO_NEARBY_LISTENERS"
            assert provider.publish_requests == []

            recipient_account, _, recipient_receive = await _add_participant(
                db,
                now=now,
                longitude=0.001,
                latitude=0,
            )
            account_ids.append(recipient_account)
            assert recipient_receive is not None
            await db.commit()

            authorized = await create_transmit_grant(
                db,
                account_id=sender_account,
                device_id=sender_device,
                receive_grant_id=sender_receive,
                idempotency_key="proximity-nonempty-audience-0001",
                settings=settings,
                provider=provider,
                now=now,
            )

            assert authorized.receive_grant_id == sender_receive
            assert authorized.replayed is False
            assert [request.enabled for request in provider.publish_requests] == [True]
            stored = await db.scalar(select(MediaGrant).where(MediaGrant.id == authorized.grant_id))
            assert stored is not None
            assert stored.outcome_code == "issued"
    finally:
        async with factory() as db:
            await db.execute(delete(Account).where(Account.id.in_(account_ids)))
            await db.commit()
        await engine.dispose()


async def _add_participant(
    db: AsyncSession,
    *,
    now: datetime,
    longitude: float,
    latitude: float,
    receive: bool = True,
    location_expires_at: datetime | None = None,
    accuracy: float = 10,
    quality: str = "usable",
    consent: str = "granted",
    grant_expires_at: datetime | None = None,
    room_ref: str = "rm_v1_7WmN4qZ2pL8cH5sT",
    account_status: str = "active",
    session_revoked: bool = False,
    cross_device_location: bool = False,
    selected_channel_id: uuid.UUID = GENERAL_CHANNEL_ID,
) -> tuple[uuid.UUID, uuid.UUID, uuid.UUID | None]:
    account = Account(
        status=account_status,
        channel_selection=ChannelSelection(channel_id=selected_channel_id),
    )
    device = Device(
        account=account,
        platform="ios",
        installation_id=f"proximity-{uuid.uuid4()}",
    )
    db.add_all([account, device])
    await db.flush()
    location_device = device
    if cross_device_location:
        location_device = Device(
            account=account,
            platform="ios",
            installation_id=f"proximity-location-{uuid.uuid4()}",
        )
        db.add(location_device)
        await db.flush()
    db.add(
        Session(
            account_id=account.id,
            device_id=device.id,
            refresh_token_hash=f"proximity-refresh-{uuid.uuid4()}",
            expires_at=(now + timedelta(minutes=10)).replace(tzinfo=None),
            revoked_at=now.replace(tzinfo=None) if session_revoked else None,
            revoke_reason="synthetic" if session_revoked else None,
        )
    )
    db.add(
        LocationConsentEvent(
            account_id=account.id,
            device_id=location_device.id,
            policy_version="location-v1",
            disclosure_version="location-disclosure-v1",
            platform="ios",
            decision=consent,
            decided_at=now,
        )
    )
    db.add(
        CurrentLocation(
            account_id=account.id,
            source_device_id=location_device.id,
            position=cast(
                WKBElement,
                WKTElement(f"POINT({longitude} {latitude})", srid=4326),
            ),
            observed_at=now,
            received_at=now,
            horizontal_accuracy_m=accuracy,
            heading_deg=None,
            speed_mps=None,
            client_sequence=1,
            expires_at=location_expires_at or now + timedelta(minutes=2),
            consent_policy_version="location-v1",
            quality_state=quality,
            version=1,
        )
    )
    grant_id: uuid.UUID | None = None
    if receive:
        grant = MediaGrant(
            account_id=account.id,
            device_id=device.id,
            grant_kind="receive",
            provider="livekit",
            provider_room_ref=room_ref,
            provider_participant_ref=f"participant_{uuid.uuid4().hex}",
            action_scope="subscribe",
            policy_version="ptt-v1",
            idempotency_key_hash="a" * 64,
            request_fingerprint="b" * 64,
            issued_at=now,
            expires_at=grant_expires_at or now + timedelta(minutes=5),
            revoked_at=None,
            outcome_code="issued",
        )
        db.add(grant)
        await db.flush()
        grant_id = grant.id
    return account.id, device.id, grant_id


@pytest.mark.skipif(
    os.getenv("ROADTALK_RUN_DATABASE_TESTS") != "1",
    reason="Set ROADTALK_RUN_DATABASE_TESTS=1 against a migrated disposable database.",
)
def test_local_mvp_two_client_private_channel_ptt_round_trip() -> None:
    asyncio.run(_local_mvp_two_client_private_channel_ptt_round_trip())


async def _local_mvp_two_client_private_channel_ptt_round_trip() -> None:
    settings = Settings(environment="test", channel_invite_pepper="test-channel-pepper")
    engine = create_async_engine(settings.database_url.get_secret_value())
    factory = async_sessionmaker(engine, expire_on_commit=False)
    now = datetime.now(UTC)
    account_ids: list[uuid.UUID] = []
    provider = FakeMediaProvider(now=lambda: now)

    try:
        async with factory() as db:
            sender, sender_device, _ = await _add_participant(
                db, now=now, longitude=0, latitude=0, receive=False
            )
            account_ids.append(sender)
            receiver, receiver_device, _ = await _add_participant(
                db, now=now, longitude=0.001, latitude=0, receive=False
            )
            account_ids.append(receiver)
            outsider, outsider_device, _ = await _add_participant(
                db, now=now, longitude=0.001, latitude=0, receive=False
            )
            account_ids.append(outsider)
            await db.commit()

        # The two clients share a private channel, but have independent identities
        # and transactions. A nearby third client stays in the public channel.
        async with factory() as db:
            channel = await create_private_channel(
                db,
                account_id=sender,
                display_label="Local MVP test",
                idempotency_key="local-mvp-create-channel",
                settings=settings,
            )
            assert channel.invite is not None
            await select_channel(db, account_id=sender, channel_id=channel.id, now=now)
            first = await create_receive_grant(
                db,
                account_id=sender,
                device_id=sender_device,
                idempotency_key="local-mvp-sender-receive",
                settings=settings,
                provider=provider,
                now=now,
            )

        async with factory() as db:
            await join_private_channel(
                db, account_id=receiver, raw_invite=channel.invite, settings=settings
            )
            await select_channel(db, account_id=receiver, channel_id=channel.id, now=now)
            second = await create_receive_grant(
                db,
                account_id=receiver,
                device_id=receiver_device,
                idempotency_key="local-mvp-receiver-receive",
                settings=settings,
                provider=provider,
                now=now,
            )

        async with factory() as db:
            third = await create_receive_grant(
                db,
                account_id=outsider,
                device_id=outsider_device,
                idempotency_key="local-mvp-outsider-receive",
                settings=settings,
                provider=provider,
                now=now,
            )

        assert first.room_ref == second.room_ref
        assert third.room_ref != first.room_ref
        assert len({first.participant_ref, second.participant_ref, third.participant_ref}) == 3
        assert all(receipt.participant_token for receipt in (first, second, third))

        # Keep the actual database eligibility finder and grant service. Only the
        # media transport is simulated; no live audio or paid provider is involved.
        provider = FakeMediaProvider(
            now=lambda: now,
            tracks=(
                ProviderTrackState(
                    room_ref=first.room_ref,
                    participant_ref=first.participant_ref,
                    track_ref="local_mvp_first_track",
                    source="microphone",
                    active=True,
                ),
                ProviderTrackState(
                    room_ref=second.room_ref,
                    participant_ref=second.participant_ref,
                    track_ref="local_mvp_second_track",
                    source="microphone",
                    active=True,
                ),
            ),
        )
        for account_id, device_id, grant, listener, track in (
            (sender, sender_device, first, second, "local_mvp_first_track"),
            (receiver, receiver_device, second, first, "local_mvp_second_track"),
        ):
            async with factory() as db:
                tx = await create_transmit_grant(
                    db,
                    account_id=account_id,
                    device_id=device_id,
                    receive_grant_id=grant.grant_id,
                    idempotency_key="local-mvp-transmit",
                    settings=settings,
                    provider=provider,
                    now=now,
                )
                assert provider.publish_requests[-1].enabled is True
                assert provider.publish_requests[-1].participant_ref == grant.participant_ref
                publication = await publish_transmit_track(
                    db,
                    account_id=account_id,
                    device_id=device_id,
                    transmit_grant_id=tx.grant_id,
                    track_ref=track,
                    settings=settings,
                    provider=provider,
                    now=now,
                )
                assert publication.delivery_state == "ready"
                assert provider.subscriptions[(grant.room_ref, track)] == frozenset(
                    {listener.participant_ref}
                )

            async with factory() as db:
                with pytest.raises(GrantError) as forbidden:
                    await release_transmit_grant(
                        db,
                        account_id=outsider,
                        device_id=outsider_device,
                        grant_id=tx.grant_id,
                        provider=provider,
                        now=now,
                    )
                assert forbidden.value.code == "PTT_GRANT_NOT_FOUND"

            async with factory() as db:
                released = await release_transmit_grant(
                    db,
                    account_id=account_id,
                    device_id=device_id,
                    grant_id=tx.grant_id,
                    provider=provider,
                    now=now,
                )
                assert released.replayed is False
                assert provider.publish_requests[-1].enabled is False
                assert provider.subscriptions[(grant.room_ref, track)] == frozenset()
                stored = await db.get(MediaGrant, tx.grant_id)
                assert stored is not None
                assert stored.revoked_at == now
                assert stored.outcome_code == "released"

        assert [request.enabled for request in provider.publish_requests] == [
            True,
            False,
            True,
            False,
        ]
        assert [request.action for request in provider.subscription_requests] == [
            "subscribe",
            "unsubscribe",
            "subscribe",
            "unsubscribe",
        ]
    finally:
        try:
            async with factory() as db:
                await db.execute(delete(MediaGrant).where(MediaGrant.account_id.in_(account_ids)))
                await db.execute(delete(Account).where(Account.id.in_(account_ids)))
                await db.commit()
        finally:
            await engine.dispose()
