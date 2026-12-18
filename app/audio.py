import subprocess
from pathlib import Path


def get_duration(video: Path) -> float:
    """Ask ffprobe how long the video is, in seconds."""
    out = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(video),
        ],
        capture_output=True, text=True, check=True,
    )
    return float(out.stdout.strip())


def extract_audio(video: Path, out_path: Path) -> Path:
    """Strip the video and save mono 16 kHz WAV, which is what Whisper wants."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(video),
            "-vn",                  # drop the video track
            "-ac", "1",             # mono
            "-ar", "16000",         # 16 kHz sample rate
            "-c:a", "pcm_s16le",    # plain uncompressed WAV
            str(out_path),
        ],
        check=True,
    )
    return out_path