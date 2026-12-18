import argparse

from .db import get_conn
from .ingest import ingest


def fmt(seconds: float) -> str:
    s = int(seconds)
    h, rem = divmod(s, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def show(video_id: int, limit: int):
    """Print the first few stored chunks so we can eyeball the result."""
    conn = get_conn()
    rows = conn.execute(
        """
        SELECT start_ts, end_ts, text FROM transcript_chunks
        WHERE video_id = %s ORDER BY start_ts LIMIT %s
        """,
        (video_id, limit),
    ).fetchall()
    conn.close()
    for start, end, text in rows:
        print(f"\n[{fmt(start)} -> {fmt(end)}]")
        print(f"  {text[:200]}{'...' if len(text) > 200 else ''}")


def main():
    parser = argparse.ArgumentParser(prog="vidsearch")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_ing = sub.add_parser("ingest", help="Index a video file")
    p_ing.add_argument("path")

    p_show = sub.add_parser("show", help="Print stored chunks for a video")
    p_show.add_argument("video_id", type=int)
    p_show.add_argument("--limit", type=int, default=5)

    args = parser.parse_args()
    if args.cmd == "ingest":
        ingest(args.path)
    elif args.cmd == "show":
        show(args.video_id, args.limit)


if __name__ == "__main__":
    main()