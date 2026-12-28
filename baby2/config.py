"""Load project-local settings explicitly. No model defaults are inferred."""

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class Project:
    root: Path
    device: dict[str, Any]
    sensor: dict[str, Any]
    electronics: dict[str, Any]
    daq: dict[str, Any]
    reconstruction: dict[str, Any]

    @property
    def channel_count(self) -> int:
        asic = self.electronics["asic"]
        return asic["chip_count"] * asic["channels_per_chip"]

    @classmethod
    def load(cls, root: Path) -> "Project":
        root = Path(root).resolve()

        def read(relative: str) -> dict[str, Any]:
            with (root / relative).open(encoding="utf-8") as stream:
                return json.load(stream)

        return cls(
            root=root,
            device=read("detector/Baby2/components/device/Baby2.json"),
            sensor=read("config/sensor.json"),
            electronics=read("config/electronics.json"),
            daq=read("config/daq.json"),
            reconstruction=read("config/reconstruction.json"),
        )
