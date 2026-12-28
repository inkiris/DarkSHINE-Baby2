"""Efficiency denominator, fiducial region and matching criteria remain to be defined."""

from typing import Protocol

from ..events import Cluster, Truth


class Performance(Protocol):
    def record(
        self, truth: Truth, *, triggered: bool, clusters: tuple[Cluster, ...]
    ) -> None:
        """Include untriggered events for the independent acceptance sample."""
        ...

    def summary(self) -> dict[str, float | None]:
        """Report efficiency, noise and position residuals with explicit denominators."""
        ...
