"""Mock voice boundary. Emits text chunks only."""

from typing import Iterable, Protocol


class Voice(Protocol):
    def stream(self, text: str) -> Iterable[str]: ...


class CaptionVoice:
    def stream(self, text):
        for word in text.split(" "):
            yield word + " "
