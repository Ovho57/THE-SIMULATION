"""Tests for recency- and evidence-aware action memory."""
from ai.decision import score_action
from ai.models import ActionOption, MemoryEntry, NeedState, Personality


def _score(memories):
    action = ActionOption(name="Gather", memory_tags=("gather",))
    return score_action(action, NeedState(), Personality(), memories=memories)


def test_recent_positive_memory_has_more_influence_than_old_memory():
    recent, _ = _score((MemoryEntry("Gathering worked", ("gather",), 0.8, 1000),))
    old, _ = _score((MemoryEntry("Gathering worked long ago", ("gather",), 0.8, 0),))
    assert recent > old


def test_repeated_relevant_memories_strengthen_a_lesson():
    one, _ = _score((MemoryEntry("Gathering worked", ("gather",), 0.5, 100),))
    repeated, reasons = _score((
        MemoryEntry("Gathering worked", ("gather",), 0.5, 100),
        MemoryEntry("Gathering worked again", ("gather",), 0.5, 101),
    ))
    assert repeated > one
    assert any("several relevant positive experiences" in reason for reason in reasons)


def test_unrelated_memories_do_not_change_action_score():
    baseline, _ = _score(())
    unrelated, _ = _score((MemoryEntry("Rest helped", ("rest",), 1.0, 100),))
    assert unrelated == baseline


def test_memory_influence_is_bounded():
    many = tuple(MemoryEntry(f"Success {i}", ("gather",), 1.0, 100)
                 for i in range(20))
    score, _ = _score(many)
    assert score == 9.0


def test_action_outcome_estimates_require_repeated_evidence():
    from ai.decision import reliable_action_estimates

    sparse = reliable_action_estimates({"Gather": (1, 1.0), "Explore": (1, -1.0)})
    established = reliable_action_estimates({"Gather": (30, 1.0), "Explore": (30, -1.0)})
    assert 0.0 < sparse["Gather"] < 0.5
    assert -0.5 < sparse["Explore"] < 0.0
    assert established["Gather"] > sparse["Gather"]
    assert established["Explore"] < sparse["Explore"]


def test_action_outcome_estimates_ignore_unobserved_actions():
    from ai.decision import reliable_action_estimates

    assert reliable_action_estimates({"Gather": (0, 0.9)}) == {}


def test_action_outcome_estimates_reject_invalid_evidence():
    import pytest
    from ai.decision import reliable_action_estimates

    with pytest.raises(ValueError):
        reliable_action_estimates({"Gather": (-1, 0.5)})
    with pytest.raises(ValueError):
        reliable_action_estimates({"Gather": (1, 1.5)})
