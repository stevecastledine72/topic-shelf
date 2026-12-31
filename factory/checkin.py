"""Shows what is open, what disagrees, and one next step. Run: python -m factory.checkin"""
import json
import re
import subprocess
import sys
from collections import defaultdict
from datetime import date, timedelta

IDLE_DAYS = 5


def working_days(start, end):
    return sum((start + timedelta(d)).weekday() < 5 for d in range(1, (end - start).days + 1))


def report(tickets, prs, today):
    by_number = {t["number"]: t for t in tickets}
    has_pr = {p["ticket"] for p in prs}
    lines, warnings = ["Open work"], []

    for p in prs:
        state = "spec waiting for approval" if not p["spec_approved"] else "being built" if p["draft"] else "ready to try"
        lines.append(f"- Pull request #{p['number']} {p['title']} (ticket #{p['ticket']}): {state}, checks {p['checks']}")
        owner = by_number.get(p["ticket"])
        if not owner:
            warnings.append(f"Pull request #{p['number']} has no open ticket.")
        elif not owner["assignee"]:
            warnings.append(f"Pull request #{p['number']} is open, but nobody has claimed ticket #{p['ticket']}.")
        _idle(warnings, f"pull request #{p['number']}", p["updated"], today)
    for t in tickets:
        if t["number"] not in has_pr:
            lines.append(f"- Ticket #{t['number']} {t['title']}: {'claimed by ' + t['assignee'] if t['assignee'] else 'waiting'}")
            if t["assignee"]:
                _idle(warnings, f"ticket #{t['number']}", t["updated"], today)
    if len(lines) == 1:
        lines.append("- Nothing open")

    touched = defaultdict(list)
    for p in prs:
        for f in p["files"]:
            touched[f].append(f"#{p['number']}")
    warnings += [f"{f} is being changed by {' and '.join(n)}." for f, n in sorted(touched.items()) if len(n) > 1]

    if warnings:
        lines += ["", "Needs attention"] + [f"- {w}" for w in warnings]
    return "\n".join(lines + ["", f"Next step: {_next_step(tickets, prs, has_pr)}"])


def _idle(warnings, name, updated, today):
    days = working_days(date.fromisoformat(updated[:10]), today)
    if days >= IDLE_DAYS:
        warnings.append(f"Idle: {name} has not moved for {days} working days.")


def _next_step(tickets, prs, has_pr):
    for p in prs:
        if p["checks"] == "fail":
            return f"fix the failed checks on pull request #{p['number']}."
    for p in prs:
        if not p["draft"] and p["checks"] == "pass":
            return f"try pull request #{p['number']}, then approve or reject its release."
    for p in prs:
        if not p["spec_approved"]:
            return f"read and approve the spec in pull request #{p['number']}."
    for p in prs:
        if p["draft"]:
            return f"finish building pull request #{p['number']}."
    if prs:
        return f"wait for the checks on pull request #{prs[0]['number']}."
    waiting = [t for t in tickets if t["number"] not in has_pr]
    if waiting:
        t = min(waiting, key=lambda t: (not t["assignee"], "bug" not in t["labels"], t["number"]))
        return f"{'start' if t['assignee'] else 'claim'} ticket #{t['number']}, {t['title']}."
    return "write a ticket for the next feature on the product spec's list."


def _run(*args):
    return subprocess.run(args, capture_output=True, text=True, encoding="utf-8", check=True).stdout


def _checks(rollup):
    results = {c.get("conclusion") or c.get("state") or "" for c in rollup or []}
    if results & {"FAILURE", "ERROR", "TIMED_OUT", "CANCELLED", "ACTION_REQUIRED"}:
        return "fail"
    return "pass" if results and results <= {"SUCCESS", "SKIPPED", "NEUTRAL"} else "running"


def _spec_approved(branch, ticket):
    names = _run("git", "ls-tree", "-r", "--name-only", f"origin/{branch}", "specs").splitlines()
    mine = [n for n in names if n.startswith(f"specs/{ticket}-") and n.endswith("/spec.md")]
    return all("**Status:** Approved by" in _run("git", "show", f"origin/{branch}:{n}") for n in mine)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    _run("git", "fetch", "--prune", "--quiet")
    tickets = [{"number": i["number"], "title": i["title"], "updated": i["updatedAt"],
                "assignee": i["assignees"][0]["login"] if i["assignees"] else None,
                "labels": [x["name"] for x in i["labels"]]}
               for i in json.loads(_run("gh", "issue", "list", "--limit", "200", "--json", "number,title,labels,assignees,updatedAt"))]
    prs = []
    for p in json.loads(_run("gh", "pr", "list", "--limit", "100", "--json",
                             "number,title,headRefName,isDraft,updatedAt,files,statusCheckRollup")):
        number = re.match(r"\d+", p["headRefName"])
        ticket = int(number[0]) if number else None
        prs.append({"number": p["number"], "ticket": ticket, "title": p["title"], "draft": p["isDraft"],
                    "files": [f["path"] for f in p["files"]], "updated": p["updatedAt"],
                    "checks": _checks(p["statusCheckRollup"]), "spec_approved": _spec_approved(p["headRefName"], ticket)})
    print(report(tickets, prs, date.today()))


if __name__ == "__main__":
    main()
