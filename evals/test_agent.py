"""Agent evals: runs each case in cases.yaml through ask() and checks the tool calls (trajectory) and the output.

Calls OpenAI for real. The model is not fully deterministic: a single failure may be chance, so re-run before
trusting it. Run: uv run pytest evals/ -v
"""
import json
import re
from pathlib import Path
from uuid import uuid4

import pytest
import yaml
from sqlmodel import Session, select

import app.main  # noqa: F401  loads .env and every model, like the real server
from app.agent.agent import agent, memory
from app.cities.models import City
from app.core.config import MAX_RESULTS
from app.core.database import engine
from app.musicians.models import MusicianProfile

CASES = yaml.safe_load((Path(__file__).parent / "cases.yaml").read_text(encoding="utf-8"))
TEST_CITY = "casablanca"  # the "profile" user lives here; cases about "my city" expect it


@pytest.fixture(scope="module")
def session():
    with Session(engine) as s:
        yield s


@pytest.fixture(scope="module")
def profile_user_id(session):
    """users.id of a real musician based in TEST_CITY (read-only lookup, always the same one)."""
    query = (select(MusicianProfile.user_id).join(City, MusicianProfile.city_id == City.id)
             .where(City.name == TEST_CITY, MusicianProfile.user_id.is_not(None))
             .order_by(MusicianProfile.id))
    user_id = session.exec(query).first()
    assert user_id, f"no musician with a user in {TEST_CITY}"
    return user_id


def same(expected, actual) -> bool:
    if isinstance(expected, str) and isinstance(actual, str):
        return expected.lower() == actual.lower()
    return expected == actual


def matches(call: tuple[str, dict], expect: dict) -> bool:
    name, args = call
    return name == expect["tool"] and all(same(v, args.get(k)) for k, v in expect.get("args", {}).items())


@pytest.mark.parametrize("case", CASES, ids=[c["id"] for c in CASES])
def test_case(case, session, profile_user_id, monkeypatch):
    user_id = profile_user_id if case.get("user", "profile") == "profile" else uuid4()

    # fresh conversation, then replay the earlier questions of this case (their tool calls are not checked)
    memory._history.clear()
    for earlier in case.get("history", []):
        agent.ask(session, earlier, user_id)

    # spy on run_tool (≈ Mockito spy): record every tool call, then run the real tool
    calls: list[tuple[str, dict]] = []
    real_run_tool = agent.run_tool

    def recording_run_tool(s, name, arguments, asker=None):
        calls.append((name, json.loads(arguments)))
        return real_run_tool(s, name, arguments, asker)

    monkeypatch.setattr(agent, "run_tool", recording_run_tool)

    result = agent.ask(session, case["prompt"], user_id)
    answer = result["answer"]
    musicians, posts = result["musician_profile_ids"], result["post_ids"]
    context = f"\n  calls: {calls}\n  answer: {answer!r}\n  musicians: {len(musicians)}, posts: {len(posts)}"

    try:
        # checks every case gets
        assert not re.search(r"\*\*|^#|\]\(|<[a-z]+>", answer, re.M), "answer has Markdown or HTML" + context
        assert len(musicians) <= MAX_RESULTS and len(posts) <= MAX_RESULTS, "more ids than MAX_RESULTS" + context

        # trajectory
        if "expect_call" in case:
            assert any(matches(c, case["expect_call"]) for c in calls), f"expected {case['expect_call']}" + context
        if case.get("expect_no_tool"):
            assert not calls, "expected no tool call" + context

        # output
        if "min_musicians" in case:
            assert len(musicians) >= case["min_musicians"], "too few musicians" + context
        if "max_musicians" in case:
            assert len(musicians) <= case["max_musicians"], "too many musicians" + context
        if "min_posts" in case:
            assert len(posts) >= case["min_posts"], "too few posts" + context
        if "max_posts" in case:
            assert len(posts) <= case["max_posts"], "too many posts" + context
        for text in case.get("answer_excludes", []):
            assert text not in answer, f"answer contains {text!r}" + context
    except AssertionError:
        if case.get("known_issue"):
            pytest.xfail(case["known_issue"])  # expected failure: reported as x, doesn't fail the run
        raise
