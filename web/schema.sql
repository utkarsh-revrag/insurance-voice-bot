-- One row per call handed out by the talk page. Run once in the Neon SQL Editor.
CREATE TABLE IF NOT EXISTS voice_calls (
  id         SERIAL PRIMARY KEY,
  visitor_id TEXT        NOT NULL,                -- random ID kept in the visitor's cookie
  network_id TEXT        NOT NULL,                -- scrambled internet address, not the real one
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
