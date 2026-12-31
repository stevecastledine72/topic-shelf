"""Checks on the rules every pull request must meet."""
from factory.check_pr import problems, weakened_tests

BODY = "Closes #7\n\nSpec: no change because this only alters colours\nTests: no change because nothing new to check"
APPROVED = "**Status:** Approved by Steve, 1 January 2027"
SPEC = "specs/7-save-a-link/spec.md"


def check(branch="7-save-a-link", body="Closes #7", files=(), specs=None, weakened=()):
    return problems(branch, body, list(files), specs or {}, list(weakened))


def test_a_spec_only_pull_request_passes_before_approval():
    assert check(files=[SPEC], specs={SPEC: "**Status:** Draft"}) == []


def test_a_full_feature_passes():
    files = ["site/app.js", "tests/site/test_save.py", SPEC]
    assert check(files=files, specs={SPEC: APPROVED}) == []


def test_the_branch_must_start_with_a_ticket_number():
    assert any("Branch" in p for p in check(branch="my-change"))


def test_the_pull_request_must_close_the_same_ticket():
    assert any("Closes #7" in p for p in check(body="Closes #71"))


def test_code_is_blocked_until_the_spec_is_approved():
    files = ["site/app.js", "tests/site/test_save.py", SPEC]
    assert any("not approved" in p for p in check(files=files, specs={SPEC: "**Status:** Draft"}))


def test_an_existing_draft_spec_blocks_code_even_if_the_spec_did_not_change():
    files = ["site/app.js", "tests/site/test_save.py"]
    body = "Closes #7\nSpec: no change because reasons"
    assert any("not approved" in p for p in check(body=body, files=files, specs={SPEC: "**Status:** Draft"}))


def test_code_without_a_spec_change_needs_a_reason():
    files = ["site/app.js", "tests/site/test_save.py"]
    assert any("Spec: no change" in p for p in check(files=files))
    assert any("Spec: no change" in p for p in check(files=files, body="Closes #7\nSpec: no change"))


def test_code_without_a_test_change_needs_a_reason():
    assert any("Tests: no change" in p for p in check(files=["site/app.js", SPEC], specs={SPEC: APPROVED}))


def test_a_small_change_with_both_reasons_passes():
    assert check(body=BODY, files=["site/style.css"]) == []


def test_the_untouched_template_hint_does_not_count_as_a_reason():
    body = "Closes #7\n<!-- Spec: no change because ... -->\n<!-- Tests: no change because ... -->"
    assert len(check(body=body, files=["site/style.css"])) == 2


def test_weakened_tests_must_be_declared():
    assert any("test_old" in p for p in check(weakened=["test_old"]))
    assert check(body="Closes #7\nTests removed or loosened: test_old, the button is gone", weakened=["test_old"]) == []
    assert check(body="Closes #7\nTests removed or loosened: none", weakened=["test_old"]) != []


def test_weakened_tests_are_found_in_a_diff():
    diff = "--- a/tests/site/test_a.py\n+++ b/tests/site/test_a.py\n-def test_old():\n-    assert x == 1\n+def test_new():\n"
    found = weakened_tests(diff)
    assert "test_old" in found and any("fewer checks" in f for f in found)


def test_moving_a_test_is_not_weakening_it():
    diff = "--- a/t.py\n+++ b/t.py\n-def test_a():\n-    assert x\n--- a/u.py\n+++ b/u.py\n+def test_a():\n+    assert x\n"
    assert weakened_tests(diff) == []
