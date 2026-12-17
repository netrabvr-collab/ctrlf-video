import shutil
import subprocess

from .db import get_conn


def main():
    # 1. FFmpeg tools reachable from Python?
    for tool in ("ffmpeg", "ffprobe"):
        path = shutil.which(tool)
        print(f"[{'ok' if path else 'MISSING'}] {tool}: {path}")

    # 2. Database + pgvector working?
    conn = get_conn()
    version = conn.execute("SELECT version()").fetchone()[0]
    print(f"[ok] connected: {version.split(',')[0]}")

    ext = conn.execute(
        "SELECT extversion FROM pg_extension WHERE extname = 'vector'"
    ).fetchone()
    print(f"[{'ok' if ext else 'MISSING'}] pgvector extension: {ext[0] if ext else None}")

    tables = conn.execute(
        "SELECT table_name FROM information_schema.tables WHERE table_schema = 'public'"
    ).fetchall()
    print(f"[ok] tables: {sorted(t[0] for t in tables)}")

    # 3. A real vector round-trip: store-free distance calculation
    dist = conn.execute("SELECT '[1,0,0]'::vector <=> '[0,1,0]'::vector").fetchone()[0]
    print(f"[ok] vector math works (cosine distance of perpendicular vectors = {dist})")
    conn.close()


if __name__ == "__main__":
    main()