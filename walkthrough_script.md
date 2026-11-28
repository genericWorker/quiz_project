# Quiz Project Walkthrough Script

**Target Runtime:** ~2 minutes 15 seconds (6 modular screen clips)  
**Format:** Screen capture + optional short scripted voiceover takes

---

## Pre-Recording Checklist

- [ ] Activate `.venv` in PowerShell (`.\.venv\Scripts\Activate.ps1`) at the repository root (`quiz_project`).
- [ ] Warm up the Render API once before recording live scenes (`https://quiz-api-genericworkerquiz-project.onrender.com/api/quizzes`) so cold starts do not add long pauses.
- [ ] Open VS Code with `README.md`, `models.py`, `quizfactory.py`, and `project.py` ready in tabs.
- [ ] Have a browser tab ready at `https://genericworker.github.io/quiz_project/`.
- [ ] Ensure `RUN_LIVE_RENDER_TESTS` is cleared before starting offline test clips (`Remove-Item Env:RUN_LIVE_RENDER_TESTS -ErrorAction SilentlyContinue`).

---

## Scene 1: Intro & Architecture (0:00 – 0:20)

- **Screen Action:** Open `README.md` in VS Code preview showing the project title, description, and architecture diagram.
- **On-Screen Callout:** `Python Quiz Suite — FastAPI + GitHub Pages + PySide6`
- **Voiceover Script:**
  > A Online Quiz Service App with a Python FastAPI REST service for provisioning and grading quizzes, using an object-oriented and highlly reusable quiz object model, shared across a FastAPI service on Render, a GitHub Pages CI/CD web server, and a local PySide6 desktop app, sharing the same object model. Here is an architecture diagram describing the setup."  It is has been a challenging project and a lot of fun to put together. 

  Tighter spoken read (~15 seconds):

"This online quiz service pairs a Python FastAPI API on Render with a GitHub Pages web frontend and a local PySide6 desktop app—all sharing the same object model. Here is the architecture diagram. It has been a challenging build and a lot of fun to put together."

---

## Scene 2: Domain Models & Factory (0:20 – 0:45)

- **Screen Action:** Switch to `models.py` and `quizfactory.py` in VS Code, scrolling briefly over `Quiz`, `Question`, `Answer`, and `QuizFactory.create_quizzes()`.
- **On-Screen Callout:** `models.py` + `QuizFactory.create_quizzes()`
- **Voiceover Script:**
 "The Quiz factory could be easily adapted" to "QuizFactory can be adapted" so class casing matches your code and reads smoothly aloud.

Change "without affecting other parts of the system" to "without changing the FastAPI routes, desktop UI, or tests" so viewers hear concrete payoff.

---

## Scene 3: Root Entry Point & Offline Tests (0:45 – 1:15)

- **Screen Action:** Briefly show `project.py`, then in PowerShell run `python project.py` and `pytest test_project.py -v`.
- **On-Screen Callout:** `python project.py` & `pytest test_project.py -v` (Offline `TestClient`)
- **Voiceover Script:**
Scene 3 Voiceover Options
Standard read (~22 seconds):
"At the repository root, project.py defines QuizApiChecker and main(), which default to both mode. It exercises quiz listing, bundle fetching, and answer grading in-process through TestClient first, then checks the remote server with retries and non-blocking warnings unless strict failure is enabled. Running pytest executes test_project.py and tests/ in-memory with no external server needed, while @pytest.mark.live tests stay gated behind RUN_LIVE_RENDER_TESTS=1."

Short read (~14 seconds):
"At the repository root, project.py and QuizApiChecker default to both mode—running TestClient in-process first, then remote checks with retries and bounds validation. Running pytest covers test_project.py and tests/ offline, with @pytest.mark.live gated behind RUN_LIVE_RENDER_TESTS=1."

Quick Screen Cues for Scene 3
project.py: Show QuizApiChecker (both mode default and grade_quiz_answers() score/point bounds check).

test_project.py: Briefly show parametrized quiz bundle checks, run_both() error handling, and @pytest.mark.live.

Terminal: Run pytest -m "not live" to show offline tests passing across test_project.py and tests/.

---

## Scene 4: End-to-End Local & Live Verification (`both` Mode) (1:10 – 1:30)

- **Screen Action:** In PowerShell, run `python project.py` and show step `1/2 in-process (TestClient)` followed by step `2/2 remote (Render)` completing against the live Render API.
- **On-Screen Callout:** `python project.py` — Default `both` Mode (`TestClient` + Live Render)
- **Voiceover Script:**
  > "Running `python project.py` executes `QuizApiChecker` in `both` mode by default—validating every quiz route in-process via `TestClient` first, then verifying the same quiz listing, bundle, and grading flow directly against the live FastAPI deployment on Render."

  ## Scene 4: Full `pytest` Suite — In-Process & Live Render (1:10 – 1:30)

- **Screen Action:** In PowerShell, run `$env:RUN_LIVE_RENDER_TESTS="1"; pytest -v; Remove-Item Env:RUN_LIVE_RENDER_TESTS -ErrorAction SilentlyContinue` to execute both in-process and live Render tests in one pass.
- **On-Screen Callout:** Combined `pytest` Suite (`TestClient` + Live Render)
- **Voiceover Script:**
  > "With `RUN_LIVE_RENDER_TESTS` enabled, `pytest` runs both the offline `TestClient` suite and the live Render check in one pass—verifying `QuizApiChecker` locally and against the deployed FastAPI service."

---

## Scene 5: Live Web App — GitHub Pages + Render API (1:35 – 2:00)

- **Screen Action:** Open `https://genericworker.github.io/quiz_project/` in the browser, pick a quiz topic from the dropdown, answer some questions while leaving one skipped, click submit, and pause on the score breakdown and explanations.
- **On-Screen Callout:** `GET /api/quizzes` & `POST /api/grade`
- **Voiceover Script:**
  > "In the live web app hosted on GitHub Pages, selecting a topic fetches the quiz bundle from Render, and submitting sends the selections to `/api/grade`—scoring answered and skipped questions alike and returning the total score and per-question explanations."

---

## Scene 6: PySide6 Desktop GUI (2:00 – 2:20)

- **Screen Action:** Run `python quizapp.py` locally, choose a quiz from the topic dropdown, answer questions, submit, and hold on the score summary.
- **On-Screen Callout:** Local Desktop GUI (`python quizapp.py` + `models.py` / `QuizFactory`)
- **Voiceover Script:**
  > "Finally, the PySide6 desktop GUI reuses the exact same `models.py` and `QuizFactory.create_quizzes()` classes locally without duplicating any quiz logic—delivering one shared quiz engine across desktop, web, and automated tests."

---

## Editing Notes

- Adjust target durations above to match your natural speaking pace.
- If recording silently, use the **On-Screen Callout** lines as clean title cards or captions between clips.I am won