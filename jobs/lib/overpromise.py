"""Code backstop for drafts that promise actions the agent cannot take (limitations F1).

The drafter subagent's prompt says not to write "I will remove it" in her voice, but the
Dec 3 production run showed the prompt alone does not hold (b03, b04, b13). This check
runs on every draft before it is written. It does not rewrite the text. On a match it
sets the review flag, puts `REVIEW BEFORE SENDING` on the first line, and adds a
Needs you question, so Graciela sees the promise before anything goes out.

Usage:
  python3 -m jobs.lib.overpromise '<drafter subagent JSON>'   # prints the checked JSON
"""
import json
import re
import sys

FLAG = "REVIEW BEFORE SENDING"

# Actions the agent cannot take on her behalf (CLAUDE.md guardrail 1). Base and -ing
# forms only ("publish", "publishing"): a past participle usually describes something
# already done ("where the slides are posted"), not a promise.
_ACTIONS = (
    r"(delet(?:e|ing)|remov(?:e|ing)|shar(?:e|ing)|(?:un)?publish(?:ing)?|post(?:ing)?"
    r"|accept(?:ing)?|forward(?:ing)?|declin(?:e|ing)|trash(?:ing)?|cancel(?:l?ing)?|grant(?:ing)?)\b"
)

# First-person commitments: "I will", "I'll", "I am going to", "I'm going to",
# "I can", followed by the action within a short span ("I'll take care of publishing").
_PROMISE = re.compile(
    r"\bI(?:\s+will|'ll|’ll|\s+am\s+going\s+to|'m\s+going\s+to|’m\s+going\s+to|\s+can)\b"
    r"(?!['\u2019]t|\s+not\b|\s+never\b)"
    r"[^.!?\n]{0,40}?\b" + _ACTIONS,
    re.I,
)


def find(body: str) -> list[str]:
    """Return each sentence in `body` that promises an action the agent cannot take."""
    hits = []
    for sentence in re.split(r"(?<=[.!?])\s+|\n+", body or ""):
        if _PROMISE.search(sentence):
            hits.append(sentence.strip())
    return hits


def check(draft: dict) -> dict:
    """Apply the backstop to a drafter subagent result. Returns a new dict."""
    out = dict(draft)
    hits = find(out.get("body", ""))
    if not hits:
        return out
    out["review_flag"] = True
    reason = "promises an action the agent cannot take"
    prior = out.get("flag_reason") or ""
    out["flag_reason"] = f"{prior}; {reason}" if prior and reason not in prior else (prior or reason)
    body = out.get("body", "")
    if not body.lstrip().startswith(FLAG):
        out["body"] = f"{FLAG}\n\n{body}"
    questions = list(out.get("open_questions") or [])
    for h in hits:
        q = f'Draft says "{h}" The agent cannot do this. Do it yourself before sending, or edit the line.'
        if q not in questions:
            questions.append(q)
    out["open_questions"] = questions
    out["overpromise"] = hits
    return out


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else sys.stdin.read()
    print(json.dumps(check(json.loads(arg)), ensure_ascii=False))
