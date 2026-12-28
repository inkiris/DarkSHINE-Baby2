"""Resolve real bonding and readout order without guessing strip pairs."""

import csv
from dataclasses import dataclass
from math import isfinite
from pathlib import Path

from ..config import Project


@dataclass(frozen=True)
class Bond:
    electrode_name: str
    strip_id: str
    x_center_um: float
    channel_id: int


@dataclass(frozen=True)
class Channel:
    channel_id: int
    asic_id: int
    asic_input: int
    mux_order: int


@dataclass(frozen=True)
class Routing:
    # These two tables have DIFFERENT orderings.
    by_electrode: tuple[Bond, ...]
    by_mux: tuple[Channel, ...]


def _read(path: Path, fields: tuple[str, ...]) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        if tuple(reader.fieldnames or ()) != fields:
            raise ValueError(f"{path} expects {fields}")
        rows = []
        for row in reader:
            if None in row or any(not (row[k] or "").strip() for k in fields):
                raise ValueError(f"{path}:{reader.line_num} incomplete mapping")
            rows.append({key: value.strip() for key, value in row.items()})
    if not rows:
        raise ValueError(f"Missing mapping in {path}. No default wiring is assumed.")
    return rows


def load_routing(project: Project, electrode_names: tuple[str, ...]) -> Routing:
    """Match exact RASER names. Many electrodes may feed the same channel."""
    electronics = project.electronics
    asic = electronics["asic"]
    count = project.channel_count
    expected = set(range(count))
    path = project.root / project.daq["channel_order_file"]
    rows = _read(path, ("channel_id", "asic_id", "asic_input", "mux_order"))
    channels = [Channel(**{k: int(v) for k, v in row.items()}) for row in rows]
    if len(channels) != count or {c.channel_id for c in channels} != expected:
        raise ValueError(f"{path} must list each logical channel exactly once")
    if {c.mux_order for c in channels} != expected:
        raise ValueError(f"{path} must give a complete, unique MUX order")
    inputs = {(chip, pin) for chip in range(asic["chip_count"])
              for pin in range(asic["channels_per_chip"])}
    if {(c.asic_id, c.asic_input) for c in channels} != inputs:
        raise ValueError(f"{path} has duplicate, missing or out-of-range ASIC inputs")

    path = project.root / electronics["fanin"]["bonding_file"]
    rows = _read(path, ("electrode_name", "strip_id", "x_center_um", "channel_id"))
    bonds: dict[str, Bond] = {}
    strips: set[str] = set()
    for row in rows:
        bond = Bond(row["electrode_name"], row["strip_id"],
                    float(row["x_center_um"]), int(row["channel_id"]))
        if bond.electrode_name in bonds or bond.strip_id in strips:
            raise ValueError(f"{path} repeats an electrode or strip: {bond}")
        if bond.channel_id not in expected or not isfinite(bond.x_center_um):
            raise ValueError(f"{path} contains an invalid coordinate or channel: {bond}")
        bonds[bond.electrode_name] = bond
        strips.add(bond.strip_id)
    if len(bonds) != len(electrode_names) or set(bonds) != set(electrode_names):
        raise ValueError(f"{path} must match the RASER readout electrodes exactly")
    return Routing(
        by_electrode=tuple(bonds[name] for name in electrode_names),
        by_mux=tuple(sorted(channels, key=lambda channel: channel.mux_order)),
    )
