"""Model boundaries for the IDE1140. No calibration curve is assumed."""

from dataclasses import dataclass
from typing import Protocol

from ..daq.timing import Acquisition
from ..events import StripEvent
from .fanin import Routing


@dataclass(frozen=True)
class HeldSignals:
    # Input-equivalent shaped pulse heights at the common hold time.
    # Includes baseline noise for channels without stored RASER waveforms.
    equivalent_fC: tuple[float, ...]  # logical channel order


class FrontEnd(Protocol):
    def shape_and_hold(
        self, event: StripEvent, routing: Routing, hold_s: float
    ) -> HeldSignals:
        """Apply coupling, charge-sensitive amplification, shaping and common HOLDB."""
        ...

    def multiplex(
        self, held: HeldSignals, routing: Routing, timing: Acquisition
    ) -> tuple[float, ...]:
        """Effective differential board input in V, in MUX order, including hold droop."""
        ...
