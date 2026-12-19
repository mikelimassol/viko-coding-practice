"""Script cases in the real sandbox (PLAN.md §4 and §5)."""

from services.catalog import load_catalog
from tests.helpers import (
    REPO_ROOT,
    JudgeCode,
)

_EXERCISE = load_catalog(root=REPO_ROOT / "exercises").get(slug="linked-list")
# The first two samples use only push and pop.
LINKED_LIST = _EXERCISE.model_copy(update={"samples": _EXERCISE.samples[:2]})


def linked_list(pop: str) -> str:
    """Write a LinkedList whose ``pop`` has the given body."""
    return (
        "class LinkedList:\n"
        "    def __init__(self):\n"
        "        self.items = []\n"
        "    def push(self, value):\n"
        "        self.items.append(value)\n"
        "    def pop(self):\n"
        f"        {pop}\n"
    )


def statuses(
    judge_code: JudgeCode,
    pop: str,
) -> list[list[str]]:
    """Run the samples and list each script's step statuses."""
    outcome = judge_code(LINKED_LIST, "run", linked_list(pop=pop))
    return [
        [step.status for step in sample.steps or []]
        for sample in outcome.sample_results
    ]


def test_state_is_kept_between_steps_and_fresh_for_each_case(
    judge_code: JudgeCode,
) -> None:
    assert statuses(
        judge_code=judge_code,
        pop="return self.items.pop()",
    ) == [["passed"] * 3, ["passed"] * 5]


def test_a_script_carries_on_after_a_step_that_raises(judge_code: JudgeCode) -> None:
    assert statuses(
        judge_code=judge_code,
        pop="self.items.pop(); raise KeyError('x')",
    ) == [
        ["passed", "passed", "runtime_error"],
        ["passed", "passed", "passed", "runtime_error", "runtime_error"],
    ]


def test_a_timeout_names_the_step_and_ends_the_run(judge_code: JudgeCode) -> None:
    outcome = judge_code(LINKED_LIST, "run", linked_list(pop="while True: pass"))
    assert outcome.verdict == "timeout"
    first, second = outcome.sample_results
    assert [step.status for step in first.steps or []] == [
        "passed",
        "passed",
        "timeout",
    ]
    assert {step.status for step in second.steps or []} == {"not_run"}


def test_a_result_with_a_hostile_class_never_passes(judge_code: JudgeCode) -> None:
    code = linked_list(pop="return Always()") + (
        "class Always:\n"
        "    def __eq__(self, other):\n"
        "        return True\n"
        "    def __repr__(self):\n"
        "        raise ValueError('no repr')\n"
        "    @property\n"
        "    def __dict__(self):\n"
        "        raise ValueError('no dict')\n"
    )
    outcome = judge_code(LINKED_LIST, "submit", code)
    assert outcome.verdict in ("wrong_answer", "runtime_error")
    assert outcome.hidden_summary is not None
    assert outcome.hidden_summary.not_run == 0
