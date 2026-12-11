from dotenv import load_dotenv
load_dotenv()

import streamlit as st
import db, quiz
from analyze import analyze

import os
try:
    len(st.secrets)   # loads cloud secrets
except FileNotFoundError:
    pass
password = os.environ.get("APP_PASSWORD")
if password and st.text_input("App password", type="password") != password:
    st.stop()

st.title("AI Code Ownership Auditor")

url = st.text_input("GitHub repo URL")
if st.button("Analyze") and url:
    with st.spinner("Reading history..."):
        try:
            analyze(url)
        except Exception as e:
            st.error(f"Could not analyze: {e}")

repos = db.query("SELECT id, url FROM repos ORDER BY analysed_at DESC")
if not repos:
    st.stop()
repo = st.selectbox("Analyzed repos", repos, format_func=lambda r: r["url"])["id"]

funcs = db.query("SELECT * FROM functions WHERE repo_id=%s "
                 "ORDER BY risk DESC LIMIT 5", (repo,))
if not funcs:
    st.warning("No functions found.")
    st.stop()

st.subheader("Riskiest functions")
st.dataframe([{k: f[k] for k in ("file", "name", "owner_email", "risk")} for f in funcs])
f = st.selectbox("Function", funcs, format_func=lambda f: f"{f['file']}: {f['name']}")
st.code(f["code"], language="python")
who = st.text_input("Your email")

load = "SELECT * FROM questions WHERE function_id=%s ORDER BY id"
questions = db.query(load, (f["id"],))
if not questions and st.button("Generate questions"):
    for q in quiz.make_questions(f["code"]):
        db.query("INSERT INTO questions (function_id, type, question, key_points) "
                 "VALUES (%s,%s,%s,%s)",
                 (f["id"], q["type"], q["question"], db.Jsonb(q["key_points"])))
    questions = db.query(load, (f["id"],))

if questions:
    with st.form(f"quiz_{f['id']}"):
        answers = {q["id"]: st.text_area(q["question"]) for q in questions}
        sent = st.form_submit_button("Submit")
    if sent and who:
        for q in questions:
            a = answers[q["id"]]
            r = quiz.grade(f["code"], q["question"], q["key_points"], a)
            db.query("INSERT INTO answers (question_id, respondent, answer, score, reason) "
                     "VALUES (%s,%s,%s,%s,%s)",
                     (q["id"], who, a, r["score"], r["reason"]))
            st.write(f"**{r['score']}/3** {r['reason']}")
    elif sent:
        st.error("Enter your email first.")

st.subheader("Ownership dashboard")
rows = db.query(
    "SELECT f.file, f.name, a.respondent, "
    "round(avg(a.score) / 3 * 100)::int AS percent "
    "FROM answers a JOIN questions q ON q.id = a.question_id "
    "JOIN functions f ON f.id = q.function_id "
    "WHERE f.repo_id = %s GROUP BY f.id, f.file, f.name, a.respondent "
    "ORDER BY percent", (repo,))

if not rows:
    st.info("No quiz answers yet.")
    st.stop()

for r in rows:
    r["status"] = ("🔴 Weak" if r["percent"] < 40
                   else "🟡 Partial" if r["percent"] <= 70
                   else "🟢 Strong")

st.metric("Average understanding",
          f"{round(sum(r['percent'] for r in rows) / len(rows))}%")
st.dataframe(rows)

people = {}
for r in rows:
    if r["percent"] > 70:
        people.setdefault(f"{r['file']}: {r['name']}", set()).add(r["respondent"])
single = [name for name, who_knows in people.items() if len(who_knows) == 1]
if single:
    st.warning("Only one person has shown strong understanding of: " + ", ".join(single))

import pandas as pd
st.download_button("Download report",
                   pd.DataFrame(rows).to_csv(index=False),
                   "ownership_report.csv", "text/csv")