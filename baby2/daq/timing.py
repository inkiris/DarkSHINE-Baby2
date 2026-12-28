"""A common hold instant precedes serial sampling. Times are in seconds."""

from dataclasses import dataclass
from typing import Protocol

from ..events import StripEvent
from ..electronics.fanin import Routing


@dataclass(frozen=True)
class Acquisition:
    trigger_id: int
    timestamp_ticks: int
    hold_s: float
    # One pair per MUX slot, on the same time axis as StripEvent.t0_s.
    select_s: tuple[float, ...]
    sample_s: tuple[float, ...]

    def validate(self, channels: int) -> None:
        if len(self.select_s) != channels or len(self.sample_s) != channels:
            raise ValueError("One selection and conversion is required per channel")
        previous = self.hold_s
        for select, sample in zip(self.select_s, self.sample_s, strict=True):
            if not previous <= select < sample:
                raise ValueError("Expected hold, ordered channel selection and ADC sampling")
            previous = sample


class Controller(Protocol):
    def schedule(self, event: StripEvent, routing: Routing) -> Acquisition | None:
        """Return None for a rejected trigger. Define hold delay and dead time from DAQ."""
        ...
