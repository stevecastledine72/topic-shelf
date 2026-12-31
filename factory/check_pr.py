"""Stops a pull request that breaks the project rules. Run by .github/workflows/checks.yml."""
import os
import re
import subprocess
import sys
from pathlib import Path

PRODUCT = "site/"
TESTS = "tests/"


def problems(branch, body, files, specs, weakened):
    """Return a plain-English list of what is wrong. An empty list means it passes."""
    found = []
    body = re.sub(r"<!--.*?-->", "", body or "", flags=re.S)
    match = re.fullmatch(r"(\d+)-[a-z0-9-]+", branch)
    if not match:
        return [f'Branch "{branch}" must start with its ticket number, such as 42-save-a-link.']
    ticket = match[1]
    if not re.search(rf"\bcloses #{ticket}\b", body, re.I):
        found.append(f'The description must say "Closes #{ticket}".')

    if any(f.startswith(PRODUCT) for f in files):
        for path, text in specs.items():
            if path.startswith(f"specs/{ticket}-") and not _approved(text):
                found.append(f"{path} is not approved, so building cannot start.")
        if not any(re.fullmatch(r"specs/.+/spec\.md", f) for f in files) and not _reason(body, "Spec"):
            found.append('The product changed but no spec did. Update the spec, or write "Spec: no change because" and why.')
        if not any(f.startswith(TESTS) for f in files) and not _reason(body, "Tests"):
            found.append('The product changed but no test did. Add a test, or write "Tests: no change because" and why.')

    declared = re.search(r"^Tests removed or loosened:[ \t]*(\S.*)$", body, re.I | re.M)
    if weakened and (not declared or declared[1].strip().lower().rstrip(".") == "none"):
        found.append(f'List these under "Tests removed or loosened:" and say why: {", ".join(weakened)}.')
    return found


def _approved(text):
    return re.search(r"^\*\*Status:\*\* Approved by \w+, \d", text, re.M) is not None


def _reason(body, name):
    return re.search(rf"^{name}: no change because[ \t]+\w+", body, re.I | re.M) is not None


def weakened_tests(diff):
    """Name tests that disappeared, and files left with fewer checks, from a git diff."""
    gone, added, balance = [], set(), 0
    for line in diff.splitlines():
        if line.startswith(("---", "+++")):
            continue
        test = re.match(r"[-+]\s*(?:async )?def (test_\w+)", line)
        if test:
            gone.append(test[1]) if line[0] == "-" else added.add(test[1])
        if re.match(r"[-+]\s*(assert\b|expect\()", line):
            balance += 1 if line[0] == "+" else -1
    result = [t for t in gone if t not in added]
    if balance < 0:
        result.append(f"{-balance} fewer checks in total")
    return result


def _git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8", check=True).stdout


def main():
    base = os.environ["BASE_SHA"]
    files = _git("diff", "--name-only", f"{base}...HEAD").split("\n")
    diff = _git("diff", f"{base}...HEAD", "--", TESTS)
    specs = {p.as_posix(): p.read_text(encoding="utf-8") for p in Path("specs").glob("*/spec.md")}
    found = problems(os.environ["BRANCH"], os.environ.get("PR_BODY", ""), files, specs, weakened_tests(diff))
    for problem in found:
        print(f"::error::{problem}")
    print("Project rules: " + (f"{len(found)} to fix" if found else "all met"))
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
