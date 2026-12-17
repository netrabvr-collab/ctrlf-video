CREATE EXTENSION IF NOT EXISTS vector;

-- One row per video file
CREATE TABLE IF NOT EXISTS videos (
    id         SERIAL PRIMARY KEY,
    path       TEXT UNIQUE NOT NULL,
    title      TEXT,
    duration   REAL,                              -- seconds
    status     TEXT NOT NULL DEFAULT 'pending',   -- pending | processing | done | failed
    error      TEXT,
    created_at TIMESTAMPTZ DEFAULT now()
);

-- One row per ~30s overlapping slice of the transcript
CREATE TABLE IF NOT EXISTS transcript_chunks (
    id        BIGSERIAL PRIMARY KEY,
    video_id  INT NOT NULL REFERENCES videos(id) ON DELETE CASCADE,
    start_ts  REAL NOT NULL,                      -- seconds
    end_ts    REAL NOT NULL,
    text      TEXT NOT NULL,
    embedding vector(384),                        -- bge-small-en-v1.5 gives 384 numbers
    tsv       tsvector GENERATED ALWAYS AS (to_tsvector('english', text)) STORED
);

-- Meaning search index (HNSW, cosine distance)
CREATE INDEX IF NOT EXISTS chunks_embedding_idx
    ON transcript_chunks USING hnsw (embedding vector_cosine_ops);

-- Keyword search index
CREATE INDEX IF NOT EXISTS chunks_tsv_idx
    ON transcript_chunks USING gin (tsv);

CREATE INDEX IF NOT EXISTS chunks_video_idx
    ON transcript_chunks (video_id, start_ts);