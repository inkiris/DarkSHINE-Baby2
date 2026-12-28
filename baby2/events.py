"""Internal event contracts. ADC words never contain Monte Carlo truth."""

from dataclasses import dataclass
from typing import Sequence


@dataclass(frozen=True)
class EventKey:
    run_id: str
    job_id: str
    event_id: int


@dataclass(frozen=True)
class Truth:
    key: EventKey
    particle: str
    kinetic_energy_MeV: float
    crossing_um: tuple[float, float, float] | None
    deposited_energy_MeV: float
    pairs: float


@dataclass(frozen=True)
class StripEvent:
    """Sparse waveform rows use indices into electrode_names, never ASIC IDs."""

    key: EventKey
    electrode_names: tuple[str, ...]
    t0_s: float
    dt_s: float
    n_bins: int
    electrode_indices: Sequence[int]
    current_A: Sequence[Sequence[float]]
    charge_C: Sequence[float]
    pairs: float
    event_seed: int | None


@dataclass(frozen=True)
class RawEvent:
    """Unpacked ADC words in logical channel order. No firmware layout implied."""

    key: EventKey
    timestamp_ticks: int
    trigger_id: int
    adc_words: tuple[int, ...]

    def validate(self, *, channels: int, bits: int) -> None:
        if len(self.adc_words) != channels:
            raise ValueError(f"Expected {channels} channels, got {len(self.adc_words)}")
        if any(type(word) is not int or not 0 <= word < (1 << bits) for word in self.adc_words):
            raise ValueError(f"ADC words must be unsigned {bits}-bit integer bit patterns")


@dataclass(frozen=True)
class Cluster:
    channels: tuple[int, ...]
    charge_fC: float
    # Multiple candidate positions are possible if non-neighbouring strips share a channel.
    x_candidates_um: tuple[float, ...]
