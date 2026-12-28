"""Decide whether a comment may start a proof run. Runs from main, with no keys."""

import json
import os
import re
import subprocess
import sys
import tempfile


def decide(actor, body, allowed, url):
    """Return (commit, mode), or a reason for refusing."""
    if actor.lower() not in [a.lower() for a in allowed["accounts"]]:
        return "the account isn't on the list"
    match = re.fullmatch(r"/prove ([0-9a-f]{40}) ([a-z0-9][a-z0-9-]{0,31})", body.rstrip("\r\n "))
    if not match:
        return "the comment isn't of the form /prove <commit> <mode>"
    with tempfile.TemporaryDirectory() as folder:
        subprocess.run(["git", "clone", "-q", "--bare", "--single-branch", "--branch", allowed["branch"],
                        url, folder], check=True)
        on_branch = subprocess.run(["git", "merge-base", "--is-ancestor", match.group(1), "HEAD"],
                                   cwd=folder, capture_output=True)
    if on_branch.returncode:
        return "the commit isn't on the epic's branch"
    return match.group(1), match.group(2)


def main():
    with open("allowed.json", encoding="utf-8") as handle:
        allowed = json.load(handle)
    url = os.environ.get("GATE_URL") or "https://github.com/%s" % allowed["repo"]
    answer = decide(os.environ["ACTOR"], os.environ["BODY"], allowed, url)
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
        if isinstance(answer, str):
            output.write("go=false\n")
            print("refused: " + answer)
        else:
            output.write("go=true\nsha=%s\nmode=%s\n" % answer)
            print("accepted: commit %s, mode %s" % answer)


if __name__ == "__main__":
    sys.exit(main())
