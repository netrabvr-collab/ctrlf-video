import wave
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from faster_whisper import WhisperModel

from .config import WHISPER_COMPUTE, WHISPER_DEVICE, WHISPER_MODEL


@dataclass
class Word:
    start: float  # seconds
    end: float
    text: str     # includes its leading space, e.g. " relaxation"


def load_wav(path: Path) -> np.ndarray:
    """Read our 16 kHz mono 16-bit WAV into a float32 array in [-1, 1].
    Whisper accepts this directly, so it never has to decode the file itself."""
    with wave.open(str(path), "rb") as f:
        assert f.getframerate() == 16000 and f.getnchannels() == 1, "expected 16kHz mono"
        frames = f.readframes(f.getnframes())
    return np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32768.0


def transcribe(audio_path: Path) -> list[Word]:
    print(f"[whisper] loading model '{WHISPER_MODEL}' ({WHISPER_COMPUTE})...")
    model = WhisperModel(
        WHISPER_MODEL, device=WHISPER_DEVICE, compute_type=WHISPER_COMPUTE
    )

    audio = load_wav(audio_path)
    segments, info = model.transcribe(
        audio,                  # numpy array instead of a file path
        vad_filter=True,        # ignore silence, prevents invented text
        word_timestamps=True,   # per-word times for precise chunk boundaries
        beam_size=5,
    )
    print(f"[whisper] language={info.language}, duration={info.duration:.0f}s")

    words: list[Word] = []
    for seg in segments:  # a generator: the real work happens as we loop
        for w in seg.words or []:
            words.append(Word(w.start, w.end, w.word))
        pct = 100 * seg.end / info.duration if info.duration else 0
        print(f"\r[whisper] {pct:5.1f}%", end="", flush=True)
    print()
    return words