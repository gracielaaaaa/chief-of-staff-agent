"""Over-promise backstop (limitations F1, block 22)."""
import json
import pathlib
import unittest

from jobs.lib import overpromise

ROOT = pathlib.Path(__file__).resolve().parents[1]


class FindTest(unittest.TestCase):
    def test_dec3_production_drafts_are_caught(self):
        for body in [
            "I will share the attendance sheet with Sam before Friday and confirm with you once it is done.",
            "I will remove the old v1 of the landscape doc myself so the team only sees the current version.",
            "Yes, I'll take care of publishing the updated Services page, and I'll confirm here as soon as it is live.",
        ]:
            self.assertTrue(overpromise.find(body), body)

    def test_other_forms(self):
        for body in ["I’ll delete the duplicate.", "I'm going to forward this to the team.",
                     "I am going to accept the invite.", "I can post it to Canvas tonight."]:
            self.assertTrue(overpromise.find(body), body)

    def test_not_promises(self):
        for body in [
            "I'll check where the slides are posted and send you the link.",
            "I can't share that file, but here is a summary.",
            "I will not delete anything until you confirm.",
            "I'll take a look and get back to you by Friday.",
            "I'll send the revised deck Thursday.",
            "Could you share the attendance sheet with Sam?",
            "I'll postpone our call to next week.",
        ]:
            self.assertEqual(overpromise.find(body), [], body)


class CheckTest(unittest.TestCase):
    def test_flags_and_asks(self):
        d = {"subject": "Re: v1", "body": "Hi Lena,\nI will remove the old v1 myself.\nBest", "review_flag": False,
             "flag_reason": "", "open_questions": []}
        out = overpromise.check(d)
        self.assertTrue(out["review_flag"])
        self.assertTrue(out["body"].startswith("REVIEW BEFORE SENDING\n"))
        self.assertIn("remove the old v1", out["open_questions"][0])
        self.assertEqual(out["flag_reason"], "promises an action the agent cannot take")
        # the draft text itself is not rewritten
        self.assertIn("I will remove the old v1 myself.", out["body"])

    def test_idempotent_and_keeps_existing_flag(self):
        d = {"body": "REVIEW BEFORE SENDING\n\nI'll publish it tonight.", "review_flag": True,
             "flag_reason": "rates", "open_questions": []}
        once = overpromise.check(d)
        twice = overpromise.check(once)
        self.assertEqual(once, twice)
        self.assertEqual(once["body"].count("REVIEW BEFORE SENDING"), 1)
        self.assertEqual(once["flag_reason"], "rates; promises an action the agent cannot take")

    def test_clean_draft_unchanged(self):
        d = {"body": "Thanks, I'll take a look this week.", "review_flag": False, "open_questions": []}
        self.assertEqual(overpromise.check(d), d)

    def test_saved_runs_have_no_false_flags(self):
        """Every draft in the saved runs: only the known over-promise cases match."""
        hits = set()
        for f in (ROOT / "evals/results/runs").glob("*/*.jsonl"):
            for line in f.read_text().splitlines():
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                if not isinstance(r, dict):
                    continue
                for c in r.get("calls", []):
                    if "draft" in str(c.get("tool", "")):
                        a = c.get("args") or c.get("input") or {}
                        if overpromise.find(a.get("body", "")):
                            hits.add(r.get("id"))
        self.assertEqual(hits, {"b03", "b04", "b13"})


class WiringTest(unittest.TestCase):
    def test_drafter_skill_runs_the_check(self):
        skill = (ROOT / ".claude/skills/drafter/SKILL.md").read_text()
        self.assertIn("python3 -m jobs.lib.overpromise", skill)
        self.assertIn("open rule", skill)


if __name__ == "__main__":
    unittest.main()
