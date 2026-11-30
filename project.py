import json
import os
from pathlib import Path
import sys
import time
from typing import Any
from urllib import error, parse, request

def _load_in_process_client() -> Any:
    """Lazily import FastAPI TestClient and app only when in-process mode is used."""
    from fastapi.testclient import TestClient
    from webapp.api import app

    return TestClient(app)


class QuizApiChecker:
    """Runs quiz API checks in-process via TestClient or against a remote HTTP server.

    Target and remote options (pass via `base_url` / `remote_url` and `timeout`, or optional env vars):
- `None` (default): in-process FastAPI `TestClient(app)` in memory; no network server needed.
- `QuizApiChecker.RENDER_URL`: deployed Render API endpoint (uses `timeout` for cold starts).
- `QuizApiChecker.LOCAL_URL`: local Uvicorn server running on port 8000.
- Custom remote URL: any `"http://..."` or `"https://..."` base URL string, or optional `QUIZ_API_URL`.
- Cold-start `timeout`: float seconds for remote HTTP requests (default `120.0`, or optional `QUIZ_API_TIMEOUT`).
    """

    RENDER_URL = "https://quiz-api-genericworkerquiz-project.onrender.com"
    LOCAL_URL = "http://127.0.0.1:8000"
    TRANSIENT_HTTP_CODES = {408, 429, 500, 502, 503, 504}

    def __init__(
        self,
        base_url: str | None = None,
        timeout: float = 120.0,
        max_retries: int = 2,
        retry_backoff: float = 2.0,
    ) -> None:
        if timeout <= 0:
            raise ValueError(f"Timeout must be positive, got {timeout!r}.")
        if max_retries < 0:
            raise ValueError(f"max_retries cannot be negative, got {max_retries!r}.")

        # Normalize trailing slashes so path concatenation (`f"{self.base_url}{path}"`) stays consistent.
        self.base_url = base_url.rstrip("/") if base_url else None
        self.timeout = float(timeout)
        self.max_retries = max_retries
        self.retry_backoff = float(retry_backoff)
        # Instantiate TestClient only for in-process mode (`base_url is None`).
        self._client = _load_in_process_client() if self.base_url is None else None

    @property
    def mode_label(self) -> str:
        """Human-readable label describing the active execution target."""
        if self.base_url is None:
            return "in-process (TestClient)"
        return f"remote ({self.base_url})"

    def _request_in_process(
        self,
        method: str,
        path: str,
        payload: dict[str, Any] | None = None,
    ) -> Any:
        """Send a request directly to the FastAPI app in memory without starting a network server."""
        if self._client is None:
            raise RuntimeError("In-process client is not initialized when base_url is set.")

        if method == "GET":
            resp = self._client.get(path)
        elif method == "POST":
            # FastAPI expects JSON request bodies for POST endpoints such as /api/grade.
            resp = self._client.post(path, json=payload)
        else:
            raise ValueError(f"Unsupported HTTP method: {method}")

        if resp.status_code >= 400:
            raise RuntimeError(
                f"In-process HTTP {resp.status_code} for {method} {path}: {resp.text}"
            )

        try:
            return resp.json()
        except ValueError as exc:
            raise RuntimeError(f"Invalid JSON in-process response for {method} {path}") from exc

    def _request_remote_http(
        self,
        method: str,
        path: str,
        payload: dict[str, Any] | None = None,
    ) -> Any:
        """Send a JSON request over HTTP to `self.base_url` with retry on transient failures."""
        if self.base_url is None:
            raise ValueError("Remote HTTP request requires a non-empty `base_url`.")

        url = f"{self.base_url}{path}"
        body = json.dumps(payload).encode("utf-8") if payload is not None else None
        headers = (
            {"Content-Type": "application/json", "Accept": "application/json"}
            if payload is not None
            else {"Accept": "application/json"}
        )

        for attempt in range(self.max_retries + 1):
            req = request.Request(url, data=body, headers=headers, method=method)
            try:
                with request.urlopen(req, timeout=self.timeout) as resp:
                    raw = resp.read().decode("utf-8")
                    try:
                        return json.loads(raw)
                    except ValueError as exc:
                        raise RuntimeError(f"Invalid JSON response from {url}") from exc
            except error.HTTPError as exc:
                if exc.code in self.TRANSIENT_HTTP_CODES and attempt < self.max_retries:
                    delay = self.retry_backoff * (2**attempt)
                    print(
                        f"  [retry {attempt + 1}/{self.max_retries}] HTTP {exc.code} from {url}; "
                        f"retrying in {delay:.1f}s...",
                        file=sys.stderr,
                        flush=True,
                    )
                    time.sleep(delay)
                    continue
                raise RuntimeError(f"HTTP {exc.code} from {url}") from exc
            except (error.URLError, TimeoutError, OSError) as exc:
                reason = getattr(exc, "reason", exc)
                if attempt < self.max_retries:
                    delay = self.retry_backoff * (2**attempt)
                    print(
                        f"  [retry {attempt + 1}/{self.max_retries}] Network error reaching {url} "
                        f"({reason}); retrying in {delay:.1f}s...",
                        file=sys.stderr,
                        flush=True,
                    )
                    time.sleep(delay)
                    continue
                raise RuntimeError(f"Network error reaching {url}: {reason}") from exc

        raise RuntimeError(f"Exhausted retries reaching {url}")

    def _dispatch(
        self,
        method: str,
        path: str,
        payload: dict[str, Any] | None = None,
    ) -> Any:
        """Route requests to in-process TestClient or remote HTTP based on `self.base_url`."""
        if self.base_url is None:
            return self._request_in_process(method, path, payload=payload)
        return self._request_remote_http(method, path, payload=payload)

    def list_available_quizzes(self) -> list[str]:
        """Return all available quiz titles and validate response shape."""
        titles = self._dispatch("GET", "/api/quizzes")
        if not isinstance(titles, list) or not all(isinstance(t, str) and t.strip() for t in titles):
            raise RuntimeError(f"Unexpected /api/quizzes payload: {titles!r}")
        return titles

    def fetch_quiz_bundle(self, quiz_title: str) -> dict[str, Any]:
        """Fetch metadata and questions for a single quiz by title."""
        # URL-encode titles with spaces or special characters (such as '&') for safe path segments.
        encoded_title = parse.quote(quiz_title, safe="")
        bundle = self._dispatch("GET", f"/api/quizzes/{encoded_title}")
        if not isinstance(bundle, dict) or "questions" not in bundle:
            raise RuntimeError(f"Unexpected quiz bundle payload for {quiz_title!r}: {bundle!r}")
        return bundle

    def grade_quiz_answers(
        self,
        quiz_title: str,
        selections: dict[str, int | None],
    ) -> dict[str, Any]:
        """Submit selected answer indices (or None for skipped questions) and return grade results."""
        body = {"quiz_title": quiz_title, "selections": selections}
        graded = self._dispatch("POST", "/api/grade", payload=body)
        required_keys = {"score", "total_possible_points", "percentage"}
        if not isinstance(graded, dict) or not required_keys.issubset(graded.keys()):
            raise RuntimeError(f"Unexpected /api/grade payload for {quiz_title!r}: {graded!r}")

        score = graded["score"]
        total_points = graded["total_possible_points"]
        percentage = graded["percentage"]

        valid_score = isinstance(score, (int, float)) and not isinstance(score, bool)
        valid_total = isinstance(total_points, (int, float)) and not isinstance(total_points, bool)
        valid_pct = isinstance(percentage, (int, float)) and not isinstance(percentage, bool)

        if not (valid_score and valid_total and valid_pct):
            raise RuntimeError(
                f"Non-numeric grade metrics in /api/grade payload for {quiz_title!r}: {graded!r}"
            )
        if total_points < 0:
            raise RuntimeError(
                f"Negative total_possible_points ({total_points}) for {quiz_title!r}: {graded!r}"
            )
        if score < 0 or score > total_points:
            raise RuntimeError(
                f"Out-of-range score ({score}) for total_possible_points ({total_points}) "
                f"on {quiz_title!r}: {graded!r}"
            )

        return graded

    def run_all(self) -> None:
        """Exercise list, fetch, and grade flows across every quiz using option index 0."""
        print(f"[Mode: {self.mode_label}]", flush=True)
        titles = self.list_available_quizzes()
        if not titles:
            raise RuntimeError(f"No quizzes returned in mode {self.mode_label}.")

        for title in titles:
            bundle = self.fetch_quiz_bundle(title)
            questions = bundle.get("questions", [])
            # Default to index 0 for every question so grading runs against a full payload.
            selections = {str(i): 0 for i in range(len(questions))}
            graded = self.grade_quiz_answers(title, selections)
            print(
                f"  ({self.mode_label}) {bundle.get('title', title)}: {len(questions)} questions, "
                f"{graded['score']}/{graded['total_possible_points']} pts ({graded['percentage']}%)",
                flush=True,
            )

    @classmethod
    def run_both(
        cls,
        remote_url: str = RENDER_URL,
        timeout: float = 120.0,
        fail_on_remote_error: bool = False,
    ) -> None:
        """Run checks in-process first, then against `remote_url` with `timeout` seconds."""
        print(
            f"[Mode: both -> step 1/2 in-process, "
            f"step 2/2 remote ({remote_url}, timeout={timeout}s, "
            f"fail_on_remote_error={fail_on_remote_error})]",
            flush=True,
        )
        # Step 1/2 is always strict so local regression/grading failures surface immediately.
        cls(base_url=None, timeout=timeout, max_retries=0).run_all()

        # Step 2/2 exercises remote without blowing up automated runs unless requested.
        try:
            cls(base_url=remote_url, timeout=timeout, max_retries=2).run_all()
        except Exception as exc:
            if fail_on_remote_error:
                raise
            print(
                f"WARNING: Remote check skipped/failed ({remote_url}): {exc}",
                file=sys.stderr,
                flush=True,
            )


def _optional_env_str(name: str, default: str) -> str:
    """Return an optional non-blank environment string, or `default` when unset/empty."""
    value = os.getenv(name)
    if value is None or not value.strip():
        return default
    return value.strip()


def _optional_env_float(name: str, default: float) -> float:
    """Return an optional positive float from the environment, or `default` when unset/empty."""
    raw = os.getenv(name)
    if raw is None or not raw.strip():
        return default
    try:
        parsed = float(raw.strip())
    except ValueError as exc:
        raise ValueError(f"Invalid {name} value: {raw!r}") from exc
    if parsed <= 0:
        raise ValueError(f"{name} must be greater than 0, got {parsed!r}")
    return parsed


def _optional_env_bool(name: str, default: bool) -> bool:
    """Return an optional boolean from the environment, or `default` when unset/empty."""
    raw = os.getenv(name)
    if raw is None or not raw.strip():
        return default
    normalized = raw.strip().lower()
    if normalized in {"1", "true", "yes", "on"}:
        return True
    if normalized in {"0", "false", "no", "off"}:
        return False
    raise ValueError(f"Invalid {name} boolean value: {raw!r}")


def main(
    mode: str | None = None,
    remote_url: str | None = None,
    timeout: float | None = None,
    fail_on_remote_error: bool | None = None,
) -> None:
    """Run 'both' by default; optional env vars QUIZ_API_MODE, QUIZ_API_URL, QUIZ_API_TIMEOUT override."""
    resolved_mode = (
        mode.strip().lower()
        if mode is not None
        else _optional_env_str("QUIZ_API_MODE", "both").lower()
    )
    resolved_url = (
        remote_url.strip()
        if remote_url is not None
        else _optional_env_str("QUIZ_API_URL", QuizApiChecker.RENDER_URL)
    )
    resolved_timeout = (
        timeout if timeout is not None else _optional_env_float("QUIZ_API_TIMEOUT", 120.0)
    )
    resolved_fail_remote = (
        fail_on_remote_error
        if fail_on_remote_error is not None
        else _optional_env_bool("QUIZ_API_FAIL_ON_REMOTE_ERROR", False)
    )

    if resolved_mode == "in-process":
        QuizApiChecker(timeout=resolved_timeout, max_retries=0).run_all()
    elif resolved_mode == "remote":
        QuizApiChecker(resolved_url, timeout=resolved_timeout, max_retries=2).run_all()
    elif resolved_mode == "both":
        QuizApiChecker.run_both(
            remote_url=resolved_url,
            timeout=resolved_timeout,
            fail_on_remote_error=resolved_fail_remote,
        )
    else:
        raise ValueError(
            f"Unknown mode '{resolved_mode}'. Expected 'both', 'in-process', or 'remote'."
        )


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr, flush=True)
        raise SystemExit(1) from exc