"""
Generic CSV/JSON snapshot loader for CARA Template.

Allows any state, county, Tribal nation, or international jurisdiction to drop
static national or local datasets into ``data/snapshots/`` without writing
custom connector code.

Supported file formats inside ``data/snapshots/``:
  1. ``<connector_name>.json`` — either a dict keyed by jurisdiction ID
     (e.g. 5-digit US county FIPS ``"27053"`` or GADM/district ID) or a list of
     row objects containing an ``id`` / ``fips`` / ``jurisdiction_id`` field.
  2. ``<connector_name>.csv`` — standard CSV with a header row containing an
     ``id``, ``fips``, ``county_fips``, or ``jurisdiction_id`` column. Numeric
     values are automatically parsed as floats.
  3. Bundled demo fallback: if no user snapshot exists for a connector and
     ``data/snapshots/sample_<short_name>.json`` exists (for example
     ``sample_mn.json``), the loader can serve clearly marked sample data so a
     first-time user can explore a working dashboard immediately.
"""

import csv
import json
import logging
import os
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)

SNAPSHOT_DIR = os.path.join("data", "snapshots")
ID_COLUMNS = ("id", "jurisdiction_id", "fips", "county_fips", "geoid", "gadm_gid")


def _coerce_value(val: Any) -> Any:
    if val is None or not isinstance(val, str):
        return val
    s = val.strip()
    if s == "":
        return None
    try:
        return float(s)
    except ValueError:
        return s


def _normalize_id(raw_id: Any) -> str:
    s = str(raw_id).strip()
    if s.isdigit() and len(s) == 4:
        return s.zfill(5)
    return s


def _load_json_table(path: str) -> Dict[str, Dict[str, Any]]:
    with open(path, "r", encoding="utf-8") as fh:
        payload = json.load(fh)
    if isinstance(payload, dict):
        if "records" in payload and isinstance(payload["records"], dict):
            return {_normalize_id(k): v for k, v in payload["records"].items() if isinstance(v, dict)}
        return {_normalize_id(k): v for k, v in payload.items() if isinstance(v, dict)}
    if isinstance(payload, list):
        out: Dict[str, Dict[str, Any]] = {}
        for row in payload:
            if not isinstance(row, dict):
                continue
            for col in ID_COLUMNS:
                if row.get(col) not in (None, ""):
                    out[_normalize_id(row[col])] = row
                    break
        return out
    return {}


def _load_csv_table(path: str) -> Dict[str, Dict[str, Any]]:
    out: Dict[str, Dict[str, Any]] = {}
    with open(path, "r", encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            jid = None
            for col in ID_COLUMNS:
                if row.get(col) not in (None, ""):
                    jid = _normalize_id(row[col])
                    break
            if not jid:
                continue
            out[jid] = {k.strip(): _coerce_value(v) for k, v in row.items() if k}
    return out


class SnapshotLoader:
    """Reads static jurisdiction snapshots from ``data/snapshots/``."""

    def __init__(self, snapshot_dir: str = SNAPSHOT_DIR):
        self.snapshot_dir = snapshot_dir
        self._cache: Dict[str, Dict[str, Dict[str, Any]]] = {}

    def clear_cache(self) -> None:
        self._cache.clear()

    def load_connector_table(self, connector_name: str) -> Dict[str, Dict[str, Any]]:
        if connector_name in self._cache:
            return self._cache[connector_name]

        json_path = os.path.join(self.snapshot_dir, f"{connector_name}.json")
        csv_path = os.path.join(self.snapshot_dir, f"{connector_name}.csv")
        table: Dict[str, Dict[str, Any]] = {}

        if os.path.exists(json_path):
            try:
                table = _load_json_table(json_path)
            except Exception as exc:
                logger.error("Failed to read snapshot %s: %s", json_path, exc)
        elif os.path.exists(csv_path):
            try:
                table = _load_csv_table(csv_path)
            except Exception as exc:
                logger.error("Failed to read snapshot %s: %s", csv_path, exc)

        self._cache[connector_name] = table
        return table

    def get_record(self, connector_name: str, jurisdiction_id: str) -> Optional[Dict[str, Any]]:
        table = self.load_connector_table(connector_name)
        key = _normalize_id(jurisdiction_id)
        if key in table:
            return dict(table[key])
        return None

    def has_snapshot(self, connector_name: str) -> bool:
        return bool(self.load_connector_table(connector_name))

    def load_demo_bundle(self, short_name: str) -> Dict[str, Dict[str, Dict[str, Any]]]:
        """Load optional bundled demo data (e.g. ``sample_mn.json``)."""
        if not short_name:
            return {}
        slug = short_name.strip().lower()
        path = os.path.join(self.snapshot_dir, f"sample_{slug}.json")
        if not os.path.exists(path):
            return {}
        try:
            with open(path, "r", encoding="utf-8") as fh:
                data = json.load(fh)
            return data if isinstance(data, dict) else {}
        except Exception as exc:
            logger.error("Failed to read demo bundle %s: %s", path, exc)
            return {}
