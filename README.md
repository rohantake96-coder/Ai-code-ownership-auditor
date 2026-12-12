# AI Code Ownership Auditor

Checks whether developers understand the code they committed.

**Live demo:** https://ai-code-ownership-auditor-mfyuhjwrn6id7pgzpfltdu.streamlit.app/

## How it works
1. Reads a public GitHub repo and extracts Python functions
2. Uses Git blame to find each function's owner
3. Ranks functions by risk (complexity, length, recent changes, AI co-author tags)
4. An LLM asks 3 questions about a function and grades each answer from 0 to 3
5. A dashboard shows understanding scores and a downloadable report

## Tech
Python, Streamlit, PostgreSQL (Neon), GitPython, radon, Groq API

## Deployment

The application is deployed using separate hosting platforms:

| Component | Platform |
| --- | --- |
| Web app (frontend and backend) | Streamlit Community Cloud |
| PostgreSQL Database | Neon |
| LLM API | Groq |
| Source Code | GitHub |

The app is built with Streamlit, so its interface and Python code run together as a single app. Database and API credentials are stored as secrets on Streamlit Community Cloud and are not kept in the repository.

## Run locally
1. `pip install -r requirements.txt`
2. Create a PostgreSQL database and run `schema.sql`
3. Add DATABASE_URL, LLM_API_KEY, LLM_BASE_URL and LLM_MODEL to `.env`
4. `streamlit run app.py`

## Sample report

Example output from the ownership dashboard after one quiz:

| file | name | respondent | percent | status |
| --- | --- | --- | --- | --- |
| backend/app/routers/weather.py | get_weather | demo-user | 44 | Partial |

Status bands: below 40% is Weak, 40–70% is Partial, and above 70% is Strong.

## Limitations
- Python repos only
- LLM grading can be wrong
- Users could copy answers from a chatbot
- Cannot reliably detect AI-written code
- Re-analyzing a repo deletes its quiz answers

## Pilot test
Not yet completed.

## License
MIT License. See the [LICENSE](LICENSE) file.
