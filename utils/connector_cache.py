"""
Connector data cache (cache-only request path).

The request path (dashboard, regional rollup) must NEVER call a live connector.
A background scheduler periodically fetches each connector for each jurisdiction
and writes the raw result into the connector_data_cache table; page renders read
only from that table.

Why this matters:
- Page loads stay fast and bounded. A slow or failing upstream API can never
  block or break a user request.
- The cached result is the exact dict shape a connector's fetch() returns
  (including the 'available' flag), so the domains and the regional aggregator
  see identical input whether data came from a live fetch or the cache.
"""

import logging
from datetime import datetime
from typing import Any, Dict

logger = logging.getLogger(__name__)


def store_connector_result(
    jurisdiction_id: str,
    connector_name: str,
    result: Dict[str, Any],
) -> None:
    """Upsert one connector result into the cache (one row per jurisdiction+connector)."""
    from app import db
    from models import ConnectorDataCache

    if not isinstance(result, dict):
        result = {'available': False, 'message': 'connector returned non-dict result'}

    available = bool(result.get('available'))
    error_message = None if available else result.get('message')

    row = ConnectorDataCache.query.filter_by(
        jurisdiction_id=jurisdiction_id,
        connector_name=connector_name,
    ).first()
    if row is None:
        row = ConnectorDataCache(
            jurisdiction_id=jurisdiction_id,
            connector_name=connector_name,
        )
        db.session.add(row)

    row.data = result
    row.available = available
    row.error_message = error_message
    row.fetched_at = datetime.utcnow()
    db.session.commit()


def get_cached_connector_data(jurisdiction_id: str) -> Dict[str, Dict[str, Any]]:
    """
    Return {connector_name: result_dict} for every cached connector of a
    jurisdiction. An empty dict means nothing has been refreshed yet; the domains
    will then report their data as unavailable (honest), never a fabricated zero.
    """
    from models import ConnectorDataCache

    try:
        rows = ConnectorDataCache.query.filter_by(
            jurisdiction_id=jurisdiction_id
        ).all()
    except Exception as e:
        logger.error(f"Cache read failed for {jurisdiction_id}: {e}")
        return {}

    return {row.connector_name: (row.data or {}) for row in rows}


def refresh_jurisdiction(jurisdiction_id: str, registry) -> int:
    """
    Fetch every available connector for one jurisdiction and store each result.

    This is the ONLY place a connector's live fetch() is called. It runs from the
    background scheduler, never from a request handler. Returns the number of
    connector results written.
    """
    stored = 0
    for name, connector in registry.get_all_available().items():
        try:
            result = connector.fetch(jurisdiction_id=jurisdiction_id)
        except Exception as e:
            logger.error(
                f"Connector {name} fetch failed for {jurisdiction_id}: {e}"
            )
            result = {'available': False, 'message': str(e)}
        store_connector_result(jurisdiction_id, name, result)
        stored += 1
    return stored
