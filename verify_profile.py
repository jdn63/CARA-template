"""
End-to-end smoke check for a single jurisdiction profile.

Usage:
    CARA_PROFILE=<profile> python verify_profile.py <sample_config.yaml>

Copies the given sample config into config/jurisdiction.yaml, builds the app,
and exercises the public routes through the Flask test client. Prints a PASS/FAIL
summary and exits non-zero on any failure. The scheduler is left disabled
(ENABLE_SCRAPERS=0) so the run is deterministic and makes no network calls.
"""

import os
import shutil
import sys

os.environ.setdefault("ENABLE_SCRAPERS", "0")


def main() -> int:
    if len(sys.argv) < 2:
        print("usage: python verify_profile.py <sample_config.yaml>")
        return 2

    sample = sys.argv[1]
    profile = os.environ.get("CARA_PROFILE", "international")

    if not os.path.exists(sample):
        print(f"FAIL: sample config not found: {sample}")
        return 2

    dest = os.path.join("config", "jurisdiction.yaml")
    dest_preexisted = os.path.exists(dest)
    shutil.copyfile(sample, dest)
    try:
        return _run_checks(sample, profile, dest)
    finally:
        # Keep the template's agnostic state: jurisdiction.yaml is a runtime
        # artifact and must never be committed or shipped. Remove what we
        # wrote unless it already existed before this run.
        if not dest_preexisted and os.path.exists(dest):
            os.remove(dest)


def _run_checks(sample: str, profile: str, dest: str) -> int:
    import yaml
    with open(dest, "r") as f:
        jconfig = yaml.safe_load(f) or {}

    subdivisions = jconfig.get("jurisdiction", {}).get("subdivisions", [])
    groups = jconfig.get("jurisdiction", {}).get("regional_groups", [])
    if not subdivisions:
        print("FAIL: config has no subdivisions")
        return 1
    if not groups:
        print("FAIL: config has no regional_groups")
        return 1

    first_jid = subdivisions[0]["id"]
    first_group = groups[0]["id"]

    from app import create_app
    app = create_app()
    client = app.test_client()

    checks = [
        ("GET /", "/", 200),
        ("GET /methodology", "/methodology", 200),
        (f"GET /dashboard/{first_jid}", f"/dashboard/{first_jid}", 200),
        (f"GET /region/{first_group}", f"/region/{first_group}", 200),
        (f"GET /region-data/{first_group}", f"/region-data/{first_group}", 200),
        ("GET /health", "/health", 200),
    ]

    failures = []
    for label, path, expected in checks:
        resp = client.get(path)
        ok = resp.status_code == expected
        print(f"  [{'PASS' if ok else 'FAIL'}] {label} -> {resp.status_code}")
        if not ok:
            failures.append((label, resp.status_code, resp.get_data(as_text=True)[:400]))

    # Inspect the regional rollup JSON for an honest composite score.
    resp = client.get(f"/region-data/{first_group}")
    data = resp.get_json() or {}
    score = data.get("score")
    tier = data.get("tier")
    jcount = data.get("jurisdiction_count")
    print(f"  region '{first_group}': score={score} tier={tier} jurisdictions={jcount}")
    if not isinstance(jcount, int) or jcount < 1:
        failures.append(("region jurisdiction_count", jcount, "expected >=1"))

    # Inspect the dashboard for a rendered composite.
    resp = client.get(f"/dashboard/{first_jid}")
    body = resp.get_data(as_text=True)
    name = jconfig.get("jurisdiction", {}).get("name", "")
    if name and name.split()[0] not in body:
        failures.append(("dashboard jurisdiction name", "missing", name))

    print()
    if failures:
        print(f"RESULT: FAIL ({len(failures)} issue(s)) profile={profile} config={sample}")
        for f_ in failures:
            print("   ", f_)
        return 1

    print(f"RESULT: PASS profile={profile} config={sample}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
