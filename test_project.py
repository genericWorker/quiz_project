import os
import pytest
from project import QuizApiChecker

EXPECTED_QUIZZES = {
    "Python Fundamentals": (8, 80),
    "Data Structures & Algorithms": (3, 40),
    "Relational Database Systems": (5, 55),
    "Java Object-Oriented Programming": (5, 55),
}

QUIZ_BUNDLE_CASES = [
    (title, count, points)
    for title, (count, points) in EXPECTED_QUIZZES.items()
]


def test_list_available_quizzes() -> None:
    checker = QuizApiChecker()
    titles = checker.list_available_quizzes()
    assert isinstance(titles, list)
    for expected_title in EXPECTED_QUIZZES:
        assert expected_title in titles


@pytest.mark.parametrize(
    ("quiz_title", "expected_count", "expected_total_points"),
    QUIZ_BUNDLE_CASES,
)
def test_fetch_quiz_bundle(
    quiz_title: str, expected_count: int, expected_total_points: int
) -> None:
    checker = QuizApiChecker()
    bundle = checker.fetch_quiz_bundle(quiz_title)
    assert bundle["title"] == quiz_title
    assert len(bundle["questions"]) == expected_count
    assert bundle["total_possible_points"] == expected_total_points


def test_grade_quiz_answers() -> None:
    checker = QuizApiChecker()
    quiz_title = "Data Structures & Algorithms"
    bundle = checker.fetch_quiz_bundle(quiz_title)
    questions = bundle["questions"]

    selections = {str(idx): 0 for idx in range(len(questions))}
    result = checker.grade_quiz_answers(quiz_title, selections)

    assert result["total_possible_points"] == bundle["total_possible_points"]
    assert 0 <= result["score"] <= result["total_possible_points"]
    assert len(result["items"]) == len(questions)


def test_grade_quiz_answers_with_skipped_questions() -> None:
    checker = QuizApiChecker()
    quiz_title = "Data Structures & Algorithms"
    bundle = checker.fetch_quiz_bundle(quiz_title)
    questions = bundle["questions"]

    selections: dict[str, int | None] = {
        str(idx): (0 if idx == 0 else None) for idx in range(len(questions))
    }
    result = checker.grade_quiz_answers(quiz_title, selections)

    assert result["total_possible_points"] == bundle["total_possible_points"]
    assert 0 <= result["score"] <= result["total_possible_points"]


@pytest.mark.parametrize(
    "bad_payload",
    [
        {"score": 10, "total_possible_points": -5, "percentage": 50.0},
        {"score": -1, "total_possible_points": 40, "percentage": 0.0},
        {"score": 45, "total_possible_points": 40, "percentage": 112.5},
        {"score": True, "total_possible_points": 40, "percentage": 100.0},
    ],
)
def test_grade_quiz_answers_rejects_invalid_bounds(
    monkeypatch: pytest.MonkeyPatch, bad_payload: dict[str, object]
) -> None:
    checker = QuizApiChecker()
    monkeypatch.setattr(checker, "_dispatch", lambda *args, **kwargs: bad_payload)

    with pytest.raises(RuntimeError):
        checker.grade_quiz_answers("Data Structures & Algorithms", {"0": 0})


def test_run_both_remote_error_non_blocking_by_default(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    unreachable_url = "http://127.0.0.1:9"
    QuizApiChecker.run_both(
        remote_url=unreachable_url,
        timeout=1.0,
        fail_on_remote_error=False,
    )
    captured = capsys.readouterr()
    assert "step 1/2 in-process" in captured.out
    assert "WARNING: Remote check skipped/failed" in captured.err


def test_run_both_remote_error_strict_when_enabled() -> None:
    unreachable_url = "http://127.0.0.1:9"
    with pytest.raises(RuntimeError):
        QuizApiChecker.run_both(
            remote_url=unreachable_url,
            timeout=1.0,
            fail_on_remote_error=True,
        )


@pytest.mark.live
@pytest.mark.skipif(
    os.getenv("RUN_LIVE_RENDER_TESTS") != "1",
    reason="Set RUN_LIVE_RENDER_TESTS=1 to run against live Render deployment.",
)
def test_live_render_quiz_flow() -> None:
    target_url = (os.getenv("QUIZ_API_URL") or "").strip() or QuizApiChecker.RENDER_URL
    checker = QuizApiChecker(base_url=target_url, timeout=120.0, max_retries=2)
    titles = checker.list_available_quizzes()
    assert "Python Fundamentals" in titles

    bundle = checker.fetch_quiz_bundle("Python Fundamentals")
    assert len(bundle["questions"]) == 8
    assert bundle["total_possible_points"] == 80

    selections = {str(i): 0 for i in range(len(bundle["questions"]))}
    graded = checker.grade_quiz_answers("Python Fundamentals", selections)
    assert graded["total_possible_points"] == 80