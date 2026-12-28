"""Per-plane reconstruction interfaces. Channel IDs do not imply spatial order."""

from typing import Protocol

from ..electronics.fanin import Routing
from ..events import Cluster, RawEvent


class Reconstruction(Protocol):
    def calibrate(self, raw: RawEvent) -> tuple[float | None, ...]:
        """Subtract pedestals and common mode, apply gains. None denotes a masked input."""
        ...

    def clusters(
        self, calibrated_fC: tuple[float | None, ...], routing: Routing
    ) -> tuple[Cluster, ...]:
        """Use physical neighbours and preserve ambiguous position candidates."""
        ...
