#!/usr/bin/env python3
"""Validate the committed no-activation/no-spend D09 baseline."""
import argparse
import copy
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PATH = ROOT / "infrastructure/environments/production/provider-billing-preflight.json"

def require(ok, message):
    if not ok:
        raise ValueError(message)

def validate(data):
    require(type(data["schema_version"]) is int and data["schema_version"] == 1, "schema")
    require(data["environment"] == "production" and data["mode"] == "disabled", "environment/mode")
    for key in ("activation_authorized", "recurring_spend_authorized", "real_money_authorized", "store_release_authorized"):
        require(data[key] is False, key)
    require(type(data["monthly_budget_usd"]) is int and data["monthly_budget_usd"] == 0, "zero budget required")
    require(data["approved_credentials"] == [], "credentials prohibited")
    providers = data["providers"]
    require(len(providers) == 3 and {p["name"] for p in providers} == {"premium", "payment", "store"}, "provider inventory")
    for p in providers:
        require(p["mode"] == "disabled", "provider enabled")
        for key in ("owner", "approval_id", "credential_reference", "fee_review", "kill_switch_test"):
            require(p[key] is None, "unverified provider evidence: " + key)
    for key in ("sandbox_live_separation", "budget_alerts", "tax_obligations", "store_obligations", "provider_terms"):
        require(data["review"][key] is False, "unverified review: " + key)
    require(data["review"]["billing_owner"] is None, "unverified owner")
    require(data["evidence"] == {"kind": "deterministic", "live_billing": False, "live_activation": False, "live_store_release": False}, "evidence boundary")
    auth = json.loads((PATH.parent / "launch-authorization.json").read_text())["authorization"]
    for key in ("provider_activation_authorized", "recurring_spend_authorized", "real_money_authorized"):
        require(auth[key] is False, "launch authorization mismatch: " + key)

def self_test(data):
    cases = [
        (("activation_authorized",), True),
        (("recurring_spend_authorized",), True),
        (("real_money_authorized",), True),
        (("store_release_authorized",), True),
        (("monthly_budget_usd",), 10),
        (("approved_credentials",), ["synthetic"]),
        (("providers", 0, "mode"), "live"),
        (("providers", 1, "credential_reference"), "synthetic"),
        (("providers", 2, "kill_switch_test"), "unverified"),
        (("review", "tax_obligations"), True),
        (("evidence", "live_billing"), True),
        (("providers",), []),
    ]
    for path, value in cases:
        candidate = copy.deepcopy(data)
        node = candidate
        for key in path[:-1]:
            node = node[key]
        node[path[-1]] = value
        try:
            validate(candidate)
        except ValueError:
            continue
        raise AssertionError(f"accepted unsafe mutation: {path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    data = json.loads(PATH.read_text())
    validate(data)
    if args.self_test:
        self_test(data)
    print("D09 baseline valid; provider activation and spending blocked")
