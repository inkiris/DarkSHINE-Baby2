"""Read existing RASER 6 output. This module never launches the RASER CLI."""

from collections.abc import Iterator
from pathlib import Path

from .events import EventKey, StripEvent


def strip_events(path: Path, *, run_id: str, job_id: str) -> Iterator[StripEvent]:
    """Read one current.h5 per job, keeping sparse channels and SI units."""
    from raser.core.current.currents import read_sparse_currents

    batch = read_sparse_currents(path)
    names = tuple(batch.electrodes)
    if len(set(names)) != len(names) or len(names) != batch.n_electrodes:
        raise ValueError(f"Invalid electrode name table in {path}")
    for event in batch.events:
        yield StripEvent(
            key=EventKey(run_id, job_id, int(event.event)),
            electrode_names=names,
            t0_s=event.t0,
            dt_s=batch.dt,
            n_bins=event.count,
            electrode_indices=event.index,
            current_A=event.current,
            charge_C=event.charge,
            pairs=event.pairs,
            event_seed=event.event_seed,
        )
