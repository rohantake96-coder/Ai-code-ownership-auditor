from dotenv import load_dotenv
load_dotenv()
import db

rows = db.query(
    "SELECT a.id, a.answer, q.question, q.key_points FROM answers a "
    "JOIN questions q ON q.id = a.question_id "
    "WHERE a.human_score IS NULL ORDER BY random() LIMIT 30")

for r in rows:
    print("\nQ:", r["question"])
    print("Key points:", r["key_points"])
    print("Answer:", r["answer"])
    score = ""
    while score not in ("0", "1", "2", "3"):
        score = input("Your score (0-3): ")
    db.query("UPDATE answers SET human_score=%s WHERE id=%s", (int(score), r["id"]))

s = db.query(
    "SELECT count(*) AS n, "
    "avg((score = human_score)::int) AS exact, "
    "avg((abs(score - human_score) <= 1)::int) AS close "
    "FROM answers WHERE human_score IS NOT NULL")[0]
if s["n"]:
    print(f"\nGraded {s['n']} | exact match {s['exact']:.0%} | within 1 point {s['close']:.0%}")
    