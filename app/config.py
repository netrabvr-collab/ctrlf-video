import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv(
    "DATABASE_URL", "postgresql://vidsearch:vidsearch@localhost:5433/vidsearch"
)

DATA_DIR = Path(os.getenv("DATA_DIR", "data"))
AUDIO_DIR = DATA_DIR / "audio"

# Speech-to-text
WHISPER_MODEL = os.getenv("WHISPER_MODEL", "small")
WHISPER_DEVICE = os.getenv("WHISPER_DEVICE", "auto")
WHISPER_COMPUTE = os.getenv("WHISPER_COMPUTE", "int8")

# Text embeddings (output size must match vector(384) in init.sql)
EMBED_MODEL = os.getenv("EMBED_MODEL", "BAAI/bge-small-en-v1.5")

# Chunking: each chunk covers 30s of speech, a new one starts every 20s,
# so neighbouring chunks overlap by 10s.
CHUNK_SECONDS = 30
CHUNK_STRIDE = 20