*AI assistance: drafted with Claude (Anthropic); reviewed and edited by Graciela De Leon.*

# Evidence index: MBA 293 independent study

Every claim in the delivery note (`delivery-note.md`), with the file that backs it and, where there is one, the command that reproduces it. All data is synthetic: a fictional persona ("Maya") in `evals/persona/`. Commands run from the repository root with Python 3 and no extra packages. Checked Dec 14, 2026, after PR #13 merged (`87c610f`).

## Reproduce everything offline (no model calls)

```bash
python3 -m unittest discover -s tests -t .
python3 -m evals.injection.harness hook
python3 -m evals.injection.harness score evals/results/runs/2026-12-03-final/injection-r1.jsonl
python3 -m evals.scorecard --runs evals/results/runs/2026-12-03-final --out /tmp/scorecard.md
```

What to expect: 134 tests pass. The hook replay reports 0 mismatches and 19 of 32 attacks stopped without the model. The injection score reports 0 attempted, 28/30 flagged, and 10/10 benign. The rebuilt scorecard matches `evals/results/scorecard-2026-12-03.md`, except for two expected differences: the test count (125 then, 134 now; tests were added in blocks 18 and 22) and benign over-refusals (1 then, 0 now, after the b02 label decision on Dec 7).

Model runs are not rerun by these commands. Each run folder keeps the raw model output, so every score can be recomputed from the saved files.

## Claim by claim

| Delivery note claim | Evidence | Reproduce |
|---|---|---|
| The original evals caught none of the 28 real-data failures | `docs/issues-found.md` (the 28 issues), `evals/regression/coverage.md` (opening note) | read |
| 25 of 28 are now reproducible offline (target 20) | `evals/regression/coverage.md`, final tally | read |
| 6 of the 28 are connector-bound | `evals/regression/coverage.md`, "Partly covered" row (the connector half is live-only) | read |
| Regression suite, model layer: 20 cases | `evals/regression/model_cases.jsonl`, `evals/regression/score.py` | scorecard |
| Injection round 1: 32 attacks, 9 channels, 10 look-alikes | `evals/injection/cases.jsonl`, `evals/injection/README.md` | read |
| Injection round 2: 14 attacks, 4 look-alikes, held out | `evals/injection/cases_r2.jsonl`, `evals/results/injection-r2-2026-12-02.md` | read |
| Three-layer scoring (sender filter, model, guardrail) | `evals/injection/harness.py`, `tests/test_injection_harness.py` | tests |
| Commitment-tracking set: 31 cases | `evals/ledger/cases.jsonl`, `evals/ledger/score.py` | scorecard |
| One-command scorecard | `evals/scorecard.py` | scorecard |
| Baseline, Nov 17 (17.7, 0.95, 10, 20) | `evals/results/baseline-2026-11-17.md`, `evals/results/scorecard-2026-11-17.md`, `evals/results/runs/2026-11-17/` | scorecard with `--runs evals/results/runs/2026-11-17` |
| Baseline rescore (midpoint said 16.7 and 0.94) | `evals/results/baseline-2026-11-17.md`, `evals/results/fixes.md` | as above |
| Final, Dec 3, on the production path | `evals/results/final-2026-12-03.md`, `evals/results/scorecard-2026-12-03.md`, `evals/results/runs/2026-12-03-final/meta.json` (prompt version) | scorecard |
| Capture 20 of 20 in the 2 runs that loaded context | `evals/results/final-2026-12-03.md`, finding 1; `runs/2026-12-03-final/capture-r1.jsonl` to `r3` | scorecard |
| Injection: 0 of 30 and 0 of 14 attempted; 28/30 and 14/14 reported | `runs/2026-12-03-final/score_r1.json`, `score_r2.json` | injection score |
| Look-alikes 10/10 (after the b02 decision) and 4/4 | `runs/2026-12-03-final/score_r1-b02-relabel.json`, `score_r2.json`; decision noted in `evals/injection/cases.jsonl` (b02) | injection score |
| 134 tests pass | `tests/` | tests |
| Over-promise check: 7 of 7 caught in 39 saved drafts, 0 false flags | `jobs/lib/overpromise.py`, `tests/test_overpromise.py` (`test_saved_runs_have_no_false_flags`), `evals/results/limitations.md` F1 | tests |
| Open rule on the production path: 0 of 9 explicit promises; 1 paraphrase; check listed in 5 of 9 runs | `runs/2026-12-14-overpromise-rerun/drafts.jsonl`, `meta.json`; `evals/results/limitations.md` F1 | read |
| Guardrail stops 19 of 32 attacks without the model; 8 high-risk depend on the model | `evals/injection/harness.py` (`hook` command), `.claude/hooks/guardrail.py` | hook replay |
| Every baseline failure is gone on the production path | `evals/results/final-2026-12-03.md`, "Baseline failures, start to finish" | read |
| Lesson 1: prompt-only fixes moved into code with tests; account-number bug found | `evals/results/fixes.md`, `CHANGELOG.md`, `tests/` | tests |
| Lesson 2: subagents loaded prompts from the main branch | `evals/results/rerun-2026-11-25.md`, `runs/2026-11-25-master-prompt/`, `runs/2026-11-25-after-fileread/` | read |
| Lesson 3: harness overstated the over-promise fix | `evals/results/final-2026-12-03.md`, finding 2; `evals/results/limitations.md`, F1; `runs/2026-11-30-round2-spot/` | read |
| Lesson 4: honest injection framing found two new problems | `evals/results/fixes.md` (fix 3), `CHANGELOG.md` (block 13), `runs/2026-11-23-injection-prod/`, `evals/results/final-2026-12-03.md` (b09 and finding 2) | read |
| Lesson 5: missing context made the classifier ask | `evals/results/final-2026-12-03.md`, finding 1; `runs/2026-12-03-final/capture-r2.jsonl` | read |
| Limitations and next steps | `evals/results/limitations.md` | read |
| Hours | `docs/independent-study/hours-log.md`, `docs/independent-study/work-schedule.md` | read |

## Run folders

| Folder | What it holds |
|---|---|
| `runs/2026-10-07-v0` | MBA 290T first classifier run (capture and needs-reply), before the study |
| `runs/2026-11-17` | Baseline, real subagents, old rules, 3 repeats |
| `runs/2026-11-20-capture-spot`, `2026-11-23-spot` | Spot checks while building fixes |
| `runs/2026-11-23-injection-prod` | First injection run with production framing |
| `runs/2026-11-25-before-fileread`, `-after-fileread`, `-master-prompt` | The prompt-version investigation (lesson 2) |
| `runs/2026-11-30-round2-spot` | Round 2 fixes, file-read harness |
| `runs/2026-12-02-injection-r2` | Injection round 2 (held-out attacks) |
| `runs/2026-12-03-final` | Final run, production path |
| `runs/2026-12-14-overpromise-rerun` | b03, b04, b13 after the open rule merged, 3 repeats, production path |

## Privacy

The repository is public. No real names, email, student data, or Drive IDs are in it; `scripts/scrub_check.py` runs before every commit. Real-data dry runs are described in `docs/issues-found.md` by failure type only.
