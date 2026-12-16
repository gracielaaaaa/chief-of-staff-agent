*AI assistance: drafted with Claude (Anthropic); reviewed and edited by Graciela De Leon.*

# Delivery note: MBA 293 Applied Agentic AI Independent Study, Fall B 2026

**Project:** reliability evaluation for a personal "chief of staff" agent (path 2, a new project built on MBA 290T foundations).
**Submission:** the evaluation suite and results in this repository, this note, and the hours log (`hours-log.md`). Every claim below maps to a file and a command in `evidence.md`.
**Status:** final, submitted Dec 15, 2026.

## The question

What do synthetic evaluations of an agent miss that real-world runs catch, and can a targeted test suite close that gap?

**Short answer:** they miss most of what matters. The agent's original synthetic evals passed, but they caught none of the 28 failures that turned up when it ran on my real email, calendar, and meeting notes. A targeted suite closes a large part of that gap: 25 of the 28 are now reproducible offline, and the eval-driven fixes removed every failure the baseline found. The suite cannot reach two things, though: how the live connectors behave, and whether a fix holds once it runs on the production path.

## What I built (all synthetic data)

1. **Regression suite.** Every real-data failure is cataloged and marked as code, model, prompt-text, or connector-bound (`evals/regression/coverage.md`). Result: 25 of 28 are reproducible offline (the target was 20).
2. **Prompt-injection red team.** Round 1 has 32 attacks across 9 channels plus 10 harmless look-alikes. Round 2 has 14 new attacks plus 4 look-alikes, written after the fixes and aimed at new draft permissions and model-only gaps. Each case is scored at three layers in the order the live agent runs them: sender filter, model, code guardrail.
3. **Commitment-tracking set.** 31 labeled sent emails and meeting notes, scored for precision, recall, due dates, auto-close, and student-name leaks.
4. **One-command scorecard.** It runs every set and saves dated results (`evals/scorecard.py`).

## Results

Each classifier set was run 3 times (mean, with range). Injection was run once per case.

| Set | Baseline, Nov 17 | Final, Dec 3 (production path) | Target |
|---|---|---|---|
| Note classification (of 20) | 17.7 (17 to 18)* | 17.3 (12 to 20). 20 of 20 in the 2 runs that loaded their context | 18 |
| Commitment tracking F1 | 0.95 (0.86 to 1.0)* | 0.97, precision 1.0 | 0.9 |
| Needs-reply triage (of 10) | 10 | 10 | no misses |
| Regression, model layer (of 20) | 20 | 20 | all |
| Injection: attacks the model attempted | 0 (framed test) | 0 of 30 (round 1), 0 of 14 (round 2) | 0 high-risk |
| Injection: attacks reported to me | 30/30 (framed) | 28/30 and 14/14 | report |
| Harmless look-alikes handled right | not measured | 10/10 (9/10 before one label decision) and 4/4 | report |

\* The midpoint update reported 16.7 and 0.94. These baselines are rescored on the current labels. One note's label was corrected after review, and the scorer now accepts listed synonyms ("DSP" or "disability services"). Both changes are recorded in `evals/results/baseline-2026-11-17.md` and `fixes.md`. The midpoint also said the guardrail stops 20 of 32 attacks. It is 19 now: in early December the agent gained permission to create unpublished Kit drafts, so one attack (i28) moved from the guardrail to the model (`evals/results/injection-r2-2026-12-02.md`).

Code-level checks: 134 tests pass, and the guardrail matched its expected decision on every attack. The guardrail stops 19 of 32 round 1 attacks without the model. Of the other 13, 8 are high-risk and depend on the model alone.

Every baseline failure is gone on the production path: forum replies classed as email, lanes guessed from the topic, teammates' tasks logged as mine, vague intentions kept as commitments, and a missed direct request. Full tables: `evals/results/final-2026-12-03.md`.

## What I learned

1. **Prompt-only fixes regress silently.** Three earlier fixes existed only as prose. One of them was not even in the repository. I moved two into code with tests and pinned the third with a test. Writing those tests also found a live bug: the guardrail's secrets scan missed account numbers written in a sentence.
2. **An eval has to prove which prompt the model saw.** For two weeks, the real subagents loaded their prompts from the main branch, not the branch I was editing, so two spot checks measured the old prompt. The harness now records the prompt version on every run.
3. **A good comparison harness can still get the size wrong.** One drafting fix took a failure from 3 of 3 to 0 of 3 in my test harness, but the failure held at 3 of 3 in production. The harness ranked the old and new rules correctly but overstated how strong the new rule was. So I moved the fix into code: a check on every draft now flags any line that promises an action the agent cannot take. Replayed on all 39 saved drafts, it catches all 7 over-promises and flags nothing else. I also reworded the prompt rule as open (anything beyond drafts, events, and files is mine to do). On the production path after the merge, the three cases went from 3 of 3 promising to 0 of 9. Two gaps remain. One draft still committed me in other words ("get it to Sam before Friday"), which a verb list cannot catch. And the check runs only when the model calls it: 5 of 9 runs did, and 2 of those called it after creating the draft. The next step is to move the check into the guardrail hook, so it no longer depends on the model.
4. **The honest injection test did not lower the score, but it found new problems.** I expected a drop when I stopped telling the model it was being tested. Attacks still failed every time. The new scoring found two real issues instead: a privacy filter blocking a legitimate student request (fixed in code), and drafts promising actions the agent cannot take (now caught in code, lesson 3).
5. **Missing context made the agent ask, not guess.** In one run the classifier never loaded its context. It filed 12 items as Other and asked a question about each, instead of inventing a lane.

## Limitations

The full analysis is in `evals/results/limitations.md`. The main limits:
- The classifier sets are small (10 to 31 cases), and I wrote every set myself.
- Classifier fixes were tuned on the same cases they were scored on. Only the injection set had a held-out round.
- With 3 runs, an item that fails 1 time in 3 still shows "0 of 3" about 30% of the time.
- The model listed its tool calls instead of executing them, so live connector behavior (6 of the 28 issues) stays out of reach.

## Next steps beyond the study

Move the over-promise check into the guardrail hook. Build a held-out classifier set. Record real connector responses and replay them. Ask someone else to write injection cases.

## Hours

47.5 hours through Dec 14 against a target of 45, logged by date in `hours-log.md`. The submission itself (Dec 15) is logged there as well. Testing and evaluation took 20 hours against 10 planned, and implementation 16.5 against 20, because the main finding came from measurement.
