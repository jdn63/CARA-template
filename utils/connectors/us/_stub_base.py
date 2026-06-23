"""
Shared base for not-yet-implemented US connector stubs.

Several connectors referenced by the us_state profile have not yet been ported
from the Wisconsin reference implementation. Each one subclasses StubUSConnector
so the template stays runnable out of the box:

- is_available() returns False, so ConnectorRegistry.get_all_available() simply
  skips the connector.
- The risk engine then treats that domain's data as absent and excludes it from
  scoring (weights renormalize over the domains that do have data). It never
  fabricates a zero score for a missing source.

To implement a real connector, replace the subclass body with a working fetch()
adapted from the Wisconsin source noted in each file's SOURCE['wisconsin_source']
and flip is_available() to reflect real availability.
"""

import logging
from typing import Any, Dict

from utils.connectors.base_connector import BaseConnector

logger = logging.getLogger(__name__)


class StubUSConnector(BaseConnector):
    """Base class for US connectors that are not yet implemented."""

    SOURCE: Dict[str, str] = {}

    def fetch(self, jurisdiction_id: str, **kwargs) -> Dict[str, Any]:
        return self._unavailable_response(
            f"{self.SOURCE.get('name', self.__class__.__name__)} is not yet "
            "implemented in this deployment. Adapt it from the Wisconsin "
            f"reference ({self.SOURCE.get('wisconsin_source', 'see docs/adapting_for_us_state.md')})."
        )

    def is_available(self) -> bool:
        return False

    def source_info(self) -> Dict[str, str]:
        return {
            'name': self.SOURCE.get('name', self.__class__.__name__),
            'url': self.SOURCE.get('url', ''),
            'update_frequency': self.SOURCE.get('update_frequency', 'unknown'),
            'license': self.SOURCE.get('license', 'Public Domain'),
            'geographic_coverage': self.SOURCE.get('geographic_coverage', 'United States'),
            'notes': self.SOURCE.get('notes', 'Stub connector — not yet implemented.'),
        }
