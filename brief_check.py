"""Deterministic quality gate for AI-generated intelligence briefs.

Usage: python brief_check.py <brief.json> <sources.json>
Exit 0 when the brief passes all checks, 1 otherwise.
"""
import json
import re
import sys

REQUIRED_BRIEF_FIELDS = ("title", "summary", "claims", "sources")
REQUIRED_CLAIM_FIELDS = ("text", "citations")
NUMBER_RE = re.compile(r"\d+(?:[.,]\d+)*")
QUOTE_RE = re.compile(r'"([^"]+)"')


def load(path):
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def normalize(text):
    return re.sub(r"\s+", " ", text).strip().lower()


def check_schema(brief):
    errors = []
    for field in REQUIRED_BRIEF_FIELDS:
        if field not in brief:
            errors.append(f"missing brief field: {field}")
    for i, claim in enumerate(brief.get("claims", [])):
        for field in REQUIRED_CLAIM_FIELDS:
            if field not in claim:
                errors.append(f"claim {i} missing field: {field}")
    return errors


def check_citations(brief):
    errors = []
    source_ids = {s.get("id") for s in brief.get("sources", [])}
    for i, claim in enumerate(brief.get("claims", [])):
        citations = claim.get("citations", [])
        if not citations:
            errors.append(f"claim {i} has no citations")
        for cid in citations:
            if cid not in source_ids:
                errors.append(f"claim {i} cites unknown source: {cid}")
    return errors


def cited_text(brief, claim):
    by_id = {s.get("id"): s.get("text", "") for s in brief.get("sources", [])}
    return " ".join(by_id.get(cid, "") for cid in claim.get("citations", []))


def check_numbers(brief):
    errors = []
    for i, claim in enumerate(brief.get("claims", [])):
        haystack = normalize(cited_text(brief, claim))
        for num in NUMBER_RE.findall(claim.get("text", "")):
            if normalize(num) not in haystack:
                errors.append(f"claim {i} has ungrounded number: {num}")
    return errors


def check_quotes(brief):
    errors = []
    for i, claim in enumerate(brief.get("claims", [])):
        haystack = normalize(cited_text(brief, claim))
        for quote in QUOTE_RE.findall(claim.get("text", "")):
            if normalize(quote) not in haystack:
                errors.append(f"claim {i} has ungrounded quote: {quote[:40]}")
    return errors


def evaluate(brief):
    errors = []
    errors += check_schema(brief)
    errors += check_citations(brief)
    errors += check_numbers(brief)
    errors += check_quotes(brief)
    return errors


def main():
    if len(sys.argv) != 3:
        print("usage: python brief_check.py <brief.json> <sources.json>")
        return 2
    brief = load(sys.argv[1])
    extra = load(sys.argv[2])
    brief.setdefault("sources", [])
    known = {s.get("id") for s in brief["sources"]}
    for src in extra.get("sources", []):
        if src.get("id") not in known:
            brief["sources"].append(src)
    errors = evaluate(brief)
    if errors:
        print("FAIL")
        for err in errors:
            print(f"- {err}")
        return 1
    print("PASS: all checks green")
    return 0


if __name__ == "__main__":
    sys.exit(main())
