"""Wire future hardware models together without supplying dummy implementations."""

from dataclasses import dataclass

from .config import Project
from .daq.timing import Controller
from .electronics.board import ADC, AnalogBoard
from .electronics.fanin import Routing
from .electronics.ide1140 import FrontEnd
from .events import RawEvent, StripEvent


@dataclass
class Readout:
    project: Project
    routing: Routing
    controller: Controller
    frontend: FrontEnd
    board: AnalogBoard
    adc: ADC

    def acquire(self, event: StripEvent) -> RawEvent | None:
        """Keep raw data in logical order regardless of the hardware MUX permutation."""
        n = self.project.channel_count
        if tuple(b.electrode_name for b in self.routing.by_electrode) != event.electrode_names:
            raise ValueError("Inconsistent RASER electrode order and bonding table")
        timing = self.controller.schedule(event, self.routing)
        if timing is None:
            return None
        timing.validate(n)
        held = self.frontend.shape_and_hold(event, self.routing, timing.hold_s)
        if len(held.equivalent_fC) != n:
            raise ValueError("Hold must include all logical channels")
        differential = self.frontend.multiplex(held, self.routing, timing)
        if len(differential) != n:
            raise ValueError("Missing MUX output")
        sampled = self.board.sample_j3(differential, timing)
        if len(sampled) != n:
            raise ValueError("Missing ADC input sample")
        serial = self.adc.convert(sampled, timing)
        by_id = {
            channel.channel_id: word
            for channel, word in zip(self.routing.by_mux, serial, strict=True)
        }
        if set(by_id) != set(range(n)):
            raise ValueError("Incomplete ADC frame")
        result = RawEvent(
            event.key, timing.timestamp_ticks, timing.trigger_id,
            tuple(by_id[i] for i in range(n)),
        )
        result.validate(channels=n, bits=self.project.electronics["adc"]["bits"])
        return result
