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
  > A Online Quiz Service App with a Python FastAPI REST service for provisioning and grading quizzes, using an object-oriented and highlly reusblabe quiz object model and shared across a FastAPI service on Render, a GitHub Pages CI/CD web server, and a local PySide6 desktop app app sharing the same object model. Here is an architecture diagram describing the setup."  It is has been a challenging and a lot of fun to put together. 

---

## Scene 2: Domain Models & Factory (0:20 – 0:45)

- **Screen Action:** Switch to `models.py` and `quizfactory.py` in VS Code, scrolling briefly over `Quiz`, `Question`, `Answer`, and `QuizFactory.create_quizzes()`.
- **On-Screen Callout:** `models.py` + `QuizFactory.create_quizzes()`
- **Voiceover Script:**
  > "All quiz definitions live in `QuizFactory.create_quizzes()`, which builds `Quiz`, `Question`, and `Answer` objects from `models.py`. Keeping quiz data in the factory decouples content from both user interfaces. The Quiz factory could be easily enhanced to use JSON, CSV Files, or a database without affecting other parts of the system. "

---

## Scene 3: Root Entry Point & Offline Tests (0:45 – 1:15)

- **Screen Action:** Briefly show `project.py`, then in PowerShell run `python project.py` and `pytest test_project.py -v`.
- **On-Screen Callout:** `python project.py` & `pytest test_project.py -v` (Offline `TestClient`)
- **Voiceover Script:**
  > "At the repository root, `project.py` exposes functions to list quizzes, fetch quiz bundles, and grade answers. Running `pytest test_project.py` exercises the FastAPI endpoints in-memory using `TestClient` with no server or network dependency."

---

## Scene 4: Optional Live Render Test (1:15 – 1:35)

- **Screen Action:** In PowerShell, run `$env:RUN_LIVE_RENDER_TESTS="1"; pytest -m live test_project.py -v`, then clean up with `Remove-Item Env:RUN_LIVE_RENDER_TESTS -ErrorAction SilentlyContinue`.
- **On-Screen Callout:** Opt-In Live Render Test (`RUN_LIVE_RENDER_TESTS=1`)
- **Voiceover Script:**
  > "When `RUN_LIVE_RENDER_TESTS` is enabled, `pytest` also verifies the same quiz flow directly against the live FastAPI deployment on Render."

---

## Scene 5: Live Web App — GitHub Pages + Render API (1:35 – 2:00)

- **Screen Action:** Open `https://genericworker.github.io/quiz_project/` in the browser, pick a quiz topic from the dropdown, answer or skip questions, click submit, and pause on the score and explanations.
- **On-Screen Callout:** `GET /api/quizzes` & `POST /api/grade`
- **Voiceover Script:**
  > "In the web app hosted on GitHub Pages, selecting a topic fetches the quiz from Render, and submitting sends selections to `/api/grade` to return the score and per-question feedback."

---

## Scene 6: PySide6 Desktop GUI (2:00 – 2:20)

- **Screen Action:** Run `python quizapp.py` locally, choose a quiz from the dropdown, submit answers, and hold on the score summary.
- **On-Screen Callout:** Local Desktop GUI (`python quizapp.py`)
- **Voiceover Script:**
  > "Finally, the PySide6 desktop GUI reuses the exact same `models.py` and `QuizFactory` classes locally without duplicating any quiz logic."

---

## Editing Notes

- Adjust target durations above to match your natural speaking pace.
- If recording silently, use the **On-Screen Callout** lines as clean title cards or captions between clips.