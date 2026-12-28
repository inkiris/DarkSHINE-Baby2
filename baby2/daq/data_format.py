"""RawEvent is an internal representation. Wire format awaits the firmware spec."""

from typing import Protocol

from ..events import RawEvent


class FrameCodec(Protocol):
    def encode(self, event: RawEvent) -> bytes: ...

    def decode(self, frame: bytes, *, run_id: str, job_id: str) -> RawEvent: ...
