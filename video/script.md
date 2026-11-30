# Quiz Service Web App Walkthrough Script

**Target Runtime:** ~2 minutes 15 seconds (6 modular screen clips)  
**Format:** Screen capture + short scripted voiceover takes

---

## Pre-Recording Checklist

- [ ] Activate `.venv` in PowerShell (`.\.venv\Scripts\Activate.ps1`) at the repository root (`quiz_project`).
- [ ] Warm up the Render API once before recording (`https://quiz-api-genericworkerquiz-project.onrender.com/api/quizzes`) so cold starts do not add pauses.
- [ ] Open VS Code with `README.md`, `models.py`, `quizfactory.py`, `project.py`, and `test_project.py` ready in tabs.
- [ ] Have a browser tab ready at `https://genericworker.github.io/quiz_project/`.
- [ ] Clear `RUN_LIVE_RENDER_TESTS` if starting with offline commands (`Remove-Item Env:RUN_LIVE_RENDER_TESTS -ErrorAction SilentlyContinue`).

---

## Scene 1: Intro & Architecture (0:00 – 0:20)

- **Screen Action:** Open `README.md` in VS Code preview showing the project title, description, and architecture diagram.
- **On-Screen Callout:** `Python Quiz Service — FastAPI + GitHub Pages + PySide6`
- **Voiceover Script:**
 "This project demonstrates an online quiz service pairing a Python FastAPI REST API on Render, with hosted GitHub Pages web frontend and a local PySide6 desktop app—all sharing the same object model. Here is the architecture diagram describing the setup.  When the source code or quiz objects are updated on the repository changes or auto-deployed to the Fast API service. The website can be similarly updated.  The  sees the set quizzes from the API, then answers the quiz and receives back graded results, again from the API.  A PySide6 Desktop is provided for local testing and development of new quizzes.  
 ---

## Scene 2: Live Web App — GitHub Pages + Render API (0:20 – 0:45)

- **Screen Action:** Switch to `https://genericworker.github.io/quiz_project/` in the browser, pick a quiz topic from the dropdown, answer some questions while leaving one skipped, click submit, and pause on the score breakdown and explanations.
- **On-Screen Callout:** Live Web App (`GET /api/quizzes` & `POST /api/grade`)
- **Voiceover Script:**
  > "In the live web app hosted on GitHub Pages, selecting a topic fetches the quiz bundle from Render, and submitting sends the selections to `/api/grade`—scoring answered and skipped questions alike and returning the total score and per-question explanations."

---

## Scene 3: PySide6 Desktop GUI (0:45 – 1:05)

- **Screen Action:** Run `python quizapp.py` locally, choose a quiz from the topic dropdown, answer questions, submit, and hold on the score summary.
- **On-Screen Callout:** Local Desktop GUI (`python quizapp.py`)
- **Voiceover Script:**
  > "The PySide6 desktop GUI reuses the same `models.py` and `QuizFactory` as is used in the webapp. 

---

## Scene 4: Domain Models & Factory (1:05 – 1:30)

- **Screen Action:** Switch to `models.py` and `quizfactory.py` in VS Code, scrolling briefly over `Quiz`, `Author`, `Question`, `Answer`, and `QuizFactory.create_quizzes()`.
- **On-Screen Callout:** `models.py` + `QuizFactory.create_quizzes()`
- **Voiceover Script:**
  > "Under the hood, all quiz definitions live in `QuizFactory.create_quizzes()`, which builds `Quiz`, `Author`, `Question`, and `Answer` objects from `models.py`. Keeping quiz data in the factory decouples content from both user interfaces. `QuizFactory` can easily be adapted to load JSON, CSV files, or a database without changing the FastAPI service, desktop UI, or tests."

---

## Scene 5: Root Entry Point & `QuizApiChecker` (`project.py`) (1:30 – 1:55)

- **Screen Action:** Briefly show `QuizApiChecker` in `project.py` (highlighting `both` mode and `grade_quiz_answers()`), then run `python project.py` in PowerShell to show step `1/2 in-process (TestClient)` followed by step `2/2 remote (Render)`.
- **On-Screen Callout:** `python project.py` — Default `both` Mode (`TestClient` + Render)
- **Voiceover Script:**
  > "At the repository root, `project.py` defines `QuizApiChecker` and `main()`, demonstrating bundle fetching, and quiz score reporting first locally in-process via `TestClient`, then then performing the same validation against the live production Render API.  The remote test includes retries and non-blocking warnings to handle warm-up delays."

---

## Scene 6: Combined `pytest` Suite (`test_project.py` & `tests/`) (1:55 – 2:15)

- **Screen Action:** Briefly show `test_project.py` (`@pytest.mark.live` and parametrized bundle checks), then run `$env:RUN_LIVE_RENDER_TESTS="1"; pytest -v; Remove-Item Env:RUN_LIVE_RENDER_TESTS -ErrorAction SilentlyContinue` in PowerShell.
- **On-Screen Callout:** Combined `pytest` Suite (`TestClient` + Live Render)
- **Voiceover Script:**
  > "Finally, we demonstrate pytest of the  `RUN_LIVE_RENDER_TESTS` runs the full `pytest` suite across `test_project.py` and `tests/` in one pass—verifying both the offline `TestClient` checks and the live Render deployment before clearing the environment flag."

---

## Editing Notes

- Adjust target durations above to match your natural speaking pace.
- If recording silently, use the **On-Screen Callout** lines as clean title cards or captions between clips.