#!/usr/bin/env python3
"""Check Sprint 16 traceability and disabled launch baseline."""
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
PROD = ROOT / "infrastructure/environments/production"
RECORD = ROOT / "docs/evidence/sprint-16-traceability.json"

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def main():
    data = json.loads(RECORD.read_text())
    require(data["schema_version"] == 1, "schema")
    require(data["decision"] == "NO_GO" and data["public_beta_authorized"] is False, "launch blocked")
    require(data["scope"] == "deterministic-preflight-only", "scope")
    rows = data["deliverables"]
    require([r["deliverable"] for r in rows] == [f"S16-D{i:02d}" for i in range(1,11)], "deliverables")
    require([r["issue"] for r in rows] == list(range(476,486)), "issues")
    require([r["pr"] for r in rows[:9]] == [487,488,489,494,495,498,501,507,517], "merged PR references")
    for field, prefix in (("requirements", "S16-R"), ("tests", "S16-T")):
        require({v for r in rows for v in r[field]} == {f"{prefix}{i:02d}" for i in range(1,13)}, field)
    for row in rows:
        path = ROOT / row["evidence"]
        require(path.is_file() and path.stat().st_size > 0, "missing evidence")
    require(len(data["blockers"]) == 10 and all(isinstance(x,str) and x.strip() for x in data["blockers"]), "launch blockers")
    auth = json.loads((PROD / "launch-authorization.json").read_text())["authorization"]
    require(bool(auth) and all(v is False for v in auth.values()), "authorization must remain disabled")
    support = json.loads((PROD / "support-legal-preflight-contract.json").read_text())
    require(support["public_beta_ready"] is False, "support/legal blocker")
    billing = json.loads((PROD / "provider-billing-preflight.json").read_text())
    require(billing["monthly_budget_usd"] == 0 and billing["activation_authorized"] is False, "cost/provider blocker")
    for script in ("check-public-beta-authorization.py","check-dns-tls-ingress.py","check-identity-preflight.py","check-observability-preflight.py","check-backup-restore-preflight.py","check-resilience-preflight.py","check-support-legal-preflight.py","check-provider-billing-preflight.py"):
        subprocess.run([sys.executable, str(ROOT / "scripts/ci" / script), "--self-test"], check=True)
    print("Sprint 16 final traceability valid; live launch NO-GO")

if __name__ == "__main__":
    main()
