from pathlib import Path

from .audio import extract_audio, get_duration
from .chunking import make_chunks
from .config import AUDIO_DIR
from .db import get_conn
from .embeddings import embed_passages
from .transcribe import transcribe


def ingest(video_path: str) -> int:
    video = Path(video_path).resolve()
    if not video.exists():
        raise FileNotFoundError(video)

    duration = get_duration(video)
    print(f"[ingest] {video.name}: {duration/60:.1f} min")

    conn = get_conn()
    video_id = None
    try:
        # 1. Register the video (or reset it if we've seen it before)
        video_id = conn.execute(
            """
            INSERT INTO videos (path, title, duration, status)
            VALUES (%s, %s, %s, 'processing')
            ON CONFLICT (path) DO UPDATE
              SET duration = EXCLUDED.duration, status = 'processing', error = NULL
            RETURNING id
            """,
            (str(video), video.stem, duration),
        ).fetchone()[0]
        conn.commit()

        # 2. Video -> audio
        audio_path = extract_audio(video, AUDIO_DIR / f"{video.stem}.wav")

        # 3. Audio -> words with timestamps
        words = transcribe(audio_path)
        if not words:
            raise RuntimeError("No speech detected in this video.")

        # 4. Words -> overlapping chunks
        chunks = make_chunks(words)
        print(f"[ingest] {len(words)} words -> {len(chunks)} chunks")

        # 5. Chunks -> vectors
        vectors = embed_passages([c.text for c in chunks])

        # 6. Save (replace any old chunks for this video)
        conn.execute("DELETE FROM transcript_chunks WHERE video_id = %s", (video_id,))
        with conn.cursor() as cur:
            cur.executemany(
                """
                INSERT INTO transcript_chunks (video_id, start_ts, end_ts, text, embedding)
                VALUES (%s, %s, %s, %s, %s)
                """,
                [
                    (video_id, c.start, c.end, c.text, v)
                    for c, v in zip(chunks, vectors)
                ],
            )
        conn.execute("UPDATE videos SET status = 'done' WHERE id = %s", (video_id,))
        conn.commit()
        print(f"[ingest] done. video_id={video_id}")
        return video_id

    except Exception as e:
        conn.rollback()
        if video_id is not None:
            conn.execute(
                "UPDATE videos SET status = 'failed', error = %s WHERE id = %s",
                (str(e), video_id),
            )
            conn.commit()
        raise
    finally:
        conn.close()