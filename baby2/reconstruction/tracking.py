"""Future multi-plane fit using one-dimensional silicon-strip measurements."""

from dataclasses import dataclass
from typing import Mapping, Protocol

from ..events import Cluster, EventKey


@dataclass(frozen=True)
class Measurement:
    plane_id: str
    cluster_id: int
    candidate_id: int
    residual_u_um: float  # local measured coordinate, not a global 2D point


@dataclass(frozen=True)
class Track:
    key: EventKey
    origin_um: tuple[float, float, float]
    direction: tuple[float, float, float]
    measurements: tuple[Measurement, ...]
    chi2: float
    ndof: int


class TrackFitter(Protocol):
    def fit(
        self,
        key: EventKey,
        clusters_by_plane: Mapping[str, tuple[Cluster, ...]],
        *,
        excluded_planes: frozenset[str],
    ) -> tuple[Track, ...]:
        """Fit aligned planes. Exclude the DUT when predicting an independent crossing."""
        ...
