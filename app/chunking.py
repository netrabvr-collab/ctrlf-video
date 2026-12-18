from dataclasses import dataclass

from .config import CHUNK_SECONDS, CHUNK_STRIDE
from .transcribe import Word


@dataclass
class Chunk:
    start: float
    end: float
    text: str


def make_chunks(
    words: list[Word],
    window: float = CHUNK_SECONDS,
    stride: float = CHUNK_STRIDE,
) -> list[Chunk]:
    """Slide a 30s window across the transcript, moving 20s each step."""
    if not words:
        return []

    chunks: list[Chunk] = []
    win_start = words[0].start
    last_time = words[-1].end

    while win_start < last_time:
        win_end = win_start + window
        in_window = [w for w in words if win_start <= w.start < win_end]
        if in_window:
            text = "".join(w.text for w in in_window).strip()
            chunks.append(Chunk(in_window[0].start, in_window[-1].end, text))
        win_start += stride

    return chunks