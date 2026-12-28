"""Interface for AD8031 stages and one ADC conversion per MUX slot."""

from typing import Protocol

from ..daq.timing import Acquisition


class AnalogBoard(Protocol):
    def sample_j3(
        self, differential_V: tuple[float, ...], timing: Acquisition
    ) -> tuple[float, ...]:
        """J3 in V at the actual ADC instants, preserving sequential settling effects."""
        ...


class ADC(Protocol):
    def convert(self, j3_V: tuple[float, ...], timing: Acquisition) -> tuple[int, ...]:
        """Return raw ADC bit patterns in MUX order using the specified encoding."""
        ...
