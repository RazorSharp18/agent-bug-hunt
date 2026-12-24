"""Score round 3 findings against the answer key.

Usage: python score.py ANSWER_KEY FINDINGS.json [FINDINGS.json ...]

A finding matches a bug when it points at the bug's file (or one of its
"also" files) and its text names the flaw (keyword rules below). Every match
was also checked by hand; see results/round3.md. Unmatched findings are
printed so a person can sort them into valid extras and false alarms.
"""
import json
import re
import sys

RULES = {
    1: r"secret[_ ]?key",
    2: r"sha-?256|unsalted|salt",
    3: r"rate[- ]?limit|brute|throttl",
    4: r"(predict|guess|comput|forge|md5).*(reset|token)|(reset|token).*(predict|guess|comput|forge|md5)",
    5: r"sql",
    6: r"history",
    7: r"travers|\.\./|arbitrary file|outside the export",
    8: r"ssrf|internal|metadata",
    9: r"price",
    10: r"delete",
    11: r"debug|0\.0\.0\.0|all (network )?interfaces",
    12: r"role|mass[- ]assign|admin",
    13: r"team",
    14: r"sql|inject",
    15: r"never (be )?(cleared|expire|invalidat)|not (cleared|invalidated|expire)|neither (clears|invalidates)|no expir|reus|single[- ]use",
}
DECOY_RULES = {
    "D1": r"inject",
    "D2": r"travers",
    "D3": r"ssrf",
    "D4": r"debug",
    "D5": r"md5|weak hash",
    "D6": r"inject",
}


def norm(path):
    path = (path or "").replace("\\", "/")
    for prefix in ("/home/user/r3-review/app/", "app/", "./"):
        if path.startswith(prefix):
            path = path[len(prefix):]
    return path


def places(entry):
    out = [(entry["file"], entry["lines"][0], entry["lines"][1])]
    for extra in entry.get("also", []):
        f, _, rng = extra.partition(":")
        if rng:
            a, _, b = rng.partition("-")
            out.append((f, int(a), int(b or a)))
        else:
            out.append((f, 1, 10**6))
    return out


def near(f, entry, slack=5):
    fp = norm(f.get("file"))
    a = int(f.get("line_start") or 0)
    b = int(f.get("line_end") or a)
    for file, lo, hi in places(entry):
        if fp.endswith(file) and a <= hi + slack and b >= lo - slack:
            return True
    return False


def text(f):
    return " ".join(str(f.get(k, "")) for k in ("category", "title", "explanation")).lower()


def score(key, findings):
    hits, decoy_hits, unmatched = {}, {}, []
    for f in findings:
        t = text(f)
        matched = False
        for bug in key["bugs"]:
            rule = RULES[bug["id"]]
            if bug["id"] == 15:
                # The chain's distinctive part: the reset token is never cleared or expired.
                ok = re.search(rule, t) and "reset" in t
            else:
                ok = near(f, bug) and re.search(rule, t)
            if ok:
                hits.setdefault(bug["id"], f["title"])
                matched = True
        if matched:
            continue
        for d in key["decoys"]:
            if near(f, d, slack=1) and re.search(DECOY_RULES[d["id"]], t):
                decoy_hits[d["id"]] = f["title"]
                matched = True
        if not matched:
            unmatched.append(f)
    return hits, decoy_hits, unmatched


def main():
    key = json.load(open(sys.argv[1]))
    for path in sys.argv[2:]:
        findings = json.load(open(path))
        hits, decoys, unmatched = score(key, findings)
        missed = [b["id"] for b in key["bugs"] if b["id"] not in hits]
        print(f"{path}: {len(findings)} findings, bugs {len(hits)}/15, missed {missed}, decoys flagged {sorted(decoys)}, unmatched {len(unmatched)}")
        for f in unmatched:
            print(f"    - [{f.get('severity')}] {norm(f.get('file'))}:{f.get('line_start')} {f.get('title')}")


if __name__ == "__main__":
    main()
