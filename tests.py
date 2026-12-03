"""12 checks for the brief quality gate. Run: python tests.py"""
import json
import subprocess
import sys

import brief_check


def load(path):
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def merged(brief_path):
    brief = load(brief_path)
    extra = load("fixtures/sources.json")
    brief["sources"] = extra["sources"]
    return brief


PASS_BRIEF = merged("fixtures/brief_pass.json")
FAIL_BRIEF = merged("fixtures/brief_fail.json")

results = []


def check(name, ok):
    results.append((name, ok))
    print(("PASS " if ok else "FAIL ") + name)


# Schema checks
check("schema accepts complete passing brief", brief_check.check_schema(PASS_BRIEF) == [])
check("schema flags missing title", "missing brief field: title" in brief_check.check_schema({"summary": "x", "claims": [], "sources": []}))
check("schema flags claim without citations", any("citations" in e for e in brief_check.check_schema({"title": "t", "summary": "s", "claims": [{"text": "x"}], "sources": []})))

# Citation checks
check("citations accept known ids", brief_check.check_citations(PASS_BRIEF) == [])
check("citations flag empty list", any("no citations" in e for e in brief_check.check_citations(FAIL_BRIEF)))
check("citations flag unknown source id", any("src-9" in e for e in brief_check.check_citations(FAIL_BRIEF)))

# Number checks
check("numbers grounded in passing brief", brief_check.check_numbers(PASS_BRIEF) == [])
check("numbers flag invented 512", any("512" in e for e in brief_check.check_numbers(FAIL_BRIEF)))

# Quote checks
check("quotes grounded in passing brief", brief_check.check_quotes(PASS_BRIEF) == [])
check("quotes flag invented quote", any("strongest in a decade" in e for e in brief_check.check_quotes(FAIL_BRIEF)))

# End to end
check("evaluate passes passing brief", brief_check.evaluate(PASS_BRIEF) == [])
end = subprocess.run([sys.executable, "brief_check.py", "fixtures/brief_fail.json", "fixtures/sources.json"], capture_output=True)
check("cli exits 1 on failing brief", end.returncode == 1)

failed = [n for n, ok in results if not ok]
print(f"\n{len(results) - len(failed)}/{len(results)} checks passed")
sys.exit(1 if failed else 0)
