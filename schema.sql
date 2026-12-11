CREATE TABLE repos (
  id SERIAL PRIMARY KEY,
  url TEXT NOT NULL UNIQUE,
  analysed_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE functions (
  id SERIAL PRIMARY KEY,
  repo_id INT REFERENCES repos(id) ON DELETE CASCADE,
  file TEXT NOT NULL,
  name TEXT NOT NULL,
  start_line INT, end_line INT,
  code TEXT,
  owner_email TEXT,
  owner_share REAL,
  risk REAL
);

CREATE TABLE questions (
  id SERIAL PRIMARY KEY,
  function_id INT REFERENCES functions(id) ON DELETE CASCADE,
  type TEXT,
  question TEXT NOT NULL,
  key_points JSONB
);

CREATE TABLE answers (
  id SERIAL PRIMARY KEY,
  question_id INT REFERENCES questions(id) ON DELETE CASCADE,
  respondent TEXT,
  answer TEXT,
  score INT CHECK (score BETWEEN 0 AND 3),
  reason TEXT,
  human_score INT CHECK (human_score BETWEEN 0 AND 3),
  created_at TIMESTAMPTZ DEFAULT now()
);