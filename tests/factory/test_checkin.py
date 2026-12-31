"""Checks on the check-in report."""
from datetime import date

from factory.checkin import report, working_days

TODAY = date(2027, 1, 15)  # a Friday


def ticket(n, who=None, updated="2027-01-14", labels=("feature",)):
    return {"number": n, "title": f"Ticket {n}", "assignee": who, "updated": updated, "labels": list(labels)}


def pr(n, ticket_no, files=(), draft=False, checks="pass", updated="2027-01-14", approved=True):
    return {"number": n, "ticket": ticket_no, "title": f"PR {n}", "files": list(files), "draft": draft,
            "checks": checks, "updated": updated, "spec_approved": approved}


def test_two_people_changing_the_same_file_is_flagged():
    text = report([ticket(1, "a"), ticket(2, "b")], [pr(8, 1, ["site/app.js"]), pr(9, 2, ["site/app.js"])], TODAY)
    assert "site/app.js" in text and "#8" in text and "#9" in text


def test_idle_work_is_flagged_after_five_working_days():
    assert working_days(date(2027, 1, 8), TODAY) == 5
    assert "Idle" in report([ticket(1, "a", "2027-01-08")], [], TODAY)
    assert "Idle" not in report([ticket(1, "a", "2027-01-11")], [], TODAY)


def test_waiting_tickets_are_not_called_idle():
    assert "Idle" not in report([ticket(1, None, "2026-12-01")], [], TODAY)


def test_disagreements_between_tickets_and_code_are_flagged():
    assert "nobody has claimed" in report([ticket(1)], [pr(8, 1)], TODAY)
    assert "no open ticket" in report([], [pr(8, 1)], TODAY)


def test_there_is_exactly_one_next_step_and_finished_work_comes_first():
    text = report([ticket(1, "a"), ticket(2, "a"), ticket(3)],
                  [pr(8, 1, draft=True, approved=False), pr(9, 2)], TODAY)
    assert text.count("Next step:") == 1
    assert "try pull request #9" in text.split("Next step:")[1]


def test_next_step_follows_the_route():
    def step(*a):
        return report(*a, TODAY).split("Next step:")[1]
    assert "fix the failed checks on pull request #8" in step([ticket(1, "a")], [pr(8, 1, checks="fail")])
    assert "approve the spec" in step([ticket(1, "a")], [pr(8, 1, draft=True, approved=False)])
    assert "finish building" in step([ticket(1, "a")], [pr(8, 1, draft=True)])
    assert "claim ticket #4" in step([ticket(5), ticket(4)], [])
    assert "claim ticket #5" in step([ticket(5, labels=["bug"]), ticket(4)], [])
    assert "write a ticket" in step([], [])
