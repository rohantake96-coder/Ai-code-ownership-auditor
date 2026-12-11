import os, psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

def query(sql, params=()):
    with psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row) as conn:
        cur = conn.execute(sql, params)
        return cur.fetchall() if cur.description else []

def save_analysis(url, rows):
    repo_id = query("INSERT INTO repos (url) VALUES (%s) ON CONFLICT (url) "
                    "DO UPDATE SET analysed_at = now() RETURNING id", (url,))[0]["id"]
    query("DELETE FROM functions WHERE repo_id = %s", (repo_id,))
    for r in rows:
        query("INSERT INTO functions (repo_id, file, name, start_line, end_line, "
              "code, owner_email, owner_share, risk) "
              "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)",
              (repo_id, r["file"], r["name"], r["start"], r["end"],
               r["code"], r["owner"], r["share"], r["risk"]))
    return repo_id