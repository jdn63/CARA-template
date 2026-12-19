"""
Interactive setup wizard for CARA Template.

Generates a starter ``config/jurisdiction.yaml`` (and ``.env`` if missing) so a
new US state, county, Tribal nation, or international jurisdiction can get CARA
running in under two minutes without hand-editing YAML.

Interactive use:
    python setup_jurisdiction.py

Non-interactive / scripted use:
    python setup_jurisdiction.py --non-interactive \\
        --name "Colorado Risk Assessment" \\
        --short-name CO \\
        --profile us_state \\
        --country-code US \\
        --agency "Colorado Department of Public Health" \\
        --subdivisions "08031:Denver County,08013:Boulder County"
"""

import argparse
import os
import secrets
from typing import List, Tuple

import yaml


def _parse_subdivisions(raw: str) -> List[Tuple[str, str]]:
    items: List[Tuple[str, str]] = []
    for chunk in (raw or "").split(","):
        chunk = chunk.strip()
        if not chunk:
            continue
        if ":" in chunk:
            jid, name = chunk.split(":", 1)
            items.append((jid.strip(), name.strip()))
        else:
            slug = chunk.lower().replace(" ", "_")
            items.append((slug, chunk))
    return items


def build_config(
    name: str,
    short_name: str,
    profile: str,
    country_code: str,
    agency: str,
    subdivisions: List[Tuple[str, str]],
    region_name: str = "Primary Region",
) -> dict:
    subs = [
        {
            "id": jid,
            "name": jname,
            "level": 2,
            "population": 0,
            "area_sq_km": 0,
            "capital": "",
            "notes": "",
        }
        for jid, jname in subdivisions
    ]
    return {
        "jurisdiction": {
            "name": name,
            "short_name": short_name.upper(),
            "profile": profile,
            "country_code": country_code.upper(),
            "iso3166_1": country_code.upper(),
            "language": "en",
            "timezone": "America/Chicago" if profile == "us_state" else "UTC",
            "population": 0,
            "area_sq_km": 0,
            "contact": {
                "agency": agency,
                "website": "https://www.example.gov",
                "email": "preparedness@example.gov",
            },
            "geographic": {
                "gadm_country": "USA" if country_code.upper() == "US" else country_code.upper(),
                "gadm_level": 2,
                "bounding_box": {"north": 0.0, "south": 0.0, "east": 0.0, "west": 0.0},
                "center": {"lat": 0.0, "lon": 0.0},
            },
            "administrative_hierarchy": {
                "level_0": "Country",
                "level_1": "State" if profile == "us_state" else "Province / Region",
                "level_2": "County" if profile == "us_state" else "District",
                "level_3": "Municipality",
                "primary_assessment_level": 2,
            },
            "subdivisions": subs,
            "regional_groups": [
                {
                    "id": "region_1",
                    "name": region_name,
                    "label": "Region",
                    "subdivision_ids": [jid for jid, _ in subdivisions],
                }
            ],
        },
        "overrides": {
            "weights": {},
            "domain_thresholds": {},
            "custom_notes": "",
        },
    }


def write_outputs(config_data: dict, output_path: str, env_path: str = ".env", write_env: bool = True) -> None:
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as fh:
        yaml.safe_dump(config_data, fh, sort_keys=False)

    if write_env and not os.path.exists(env_path):
        profile = config_data["jurisdiction"]["profile"]
        with open(env_path, "w", encoding="utf-8") as fh:
            fh.write(f"CARA_PROFILE={profile}\n")
            fh.write(f"SESSION_SECRET={secrets.token_hex(32)}\n")
            fh.write("# Leave DATABASE_URL blank for zero-config local SQLite (cara_local.db)\n")
            fh.write("# DATABASE_URL=postgresql://user:pass@host:5432/cara\n")
            fh.write("ENABLE_SCRAPERS=1\n")


def main() -> None:
    parser = argparse.ArgumentParser(description="CARA Template interactive setup wizard.")
    parser.add_argument("--non-interactive", action="store_true")
    parser.add_argument("--name", default="My State Risk Assessment")
    parser.add_argument("--short-name", default="ST")
    parser.add_argument("--profile", choices=["us_state", "international"], default="us_state")
    parser.add_argument("--country-code", default="US")
    parser.add_argument("--agency", default="Department of Public Health")
    parser.add_argument("--subdivisions", default="00001:Example County 1,00002:Example County 2")
    parser.add_argument("--region-name", default="Region 1")
    parser.add_argument("--output", default=os.path.join("config", "jurisdiction.yaml"))
    parser.add_argument("--no-env", action="store_true")
    args = parser.parse_args()

    if args.non_interactive:
        name = args.name
        short_name = args.short_name
        profile = args.profile
        country_code = args.country_code
        agency = args.agency
        subs = _parse_subdivisions(args.subdivisions)
        region_name = args.region_name
    else:
        print("CARA Template Setup Wizard")
        print("--------------------------")
        profile = input("Profile [us_state / international] (default: us_state): ").strip() or "us_state"
        name = input("Deployment title (e.g. 'Colorado Risk Assessment'): ").strip() or "My Jurisdiction Risk Assessment"
        short_name = input("2-letter state or jurisdiction code (e.g. CO, MN, LY): ").strip() or "XX"
        country_code = "US" if profile == "us_state" else (
            input("ISO 3166-1 alpha-2 country code (e.g. LY, KE): ").strip() or short_name
        )
        agency = input("Lead public health agency name: ").strip() or "Department of Public Health"
        sub_hint = "27053:Hennepin County,27123:Ramsey County" if profile == "us_state" else "district_01:District 1,district_02:District 2"
        raw_subs = input(f"Subdivisions as id:Name pairs separated by commas (default: {sub_hint}): ").strip() or sub_hint
        subs = _parse_subdivisions(raw_subs)
        region_name = input("Name for your first regional group (default: Primary Region): ").strip() or "Primary Region"

    cfg = build_config(
        name=name,
        short_name=short_name,
        profile=profile,
        country_code=country_code,
        agency=agency,
        subdivisions=subs,
        region_name=region_name,
    )
    write_outputs(cfg, args.output, write_env=not args.no_env)
    print(f"Wrote {args.output} ({len(subs)} subdivisions).")
    print("Next step: run `python main.py` to launch your CARA dashboard locally.")


if __name__ == "__main__":
    main()
