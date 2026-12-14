# Changelog

## v0.1.0 (2026-10-07): Phase 0 scaffold
- Guardrail hook: blocks send, forward, reply, delete, trash, share, invite responses, Canvas writes, and structural Sheet/Doc deletes. Blocks all writes in dry-run and paused modes. 17 unit tests.
- Deterministic helpers: free-slot finder (working hours, protected calendar colors, office hours), edit ratio (quoted history stripped), dedupe keys.
- Skills: setup, dispatcher, drafter, ledger, edit-learner, canvas-sync, lane rules, shared run protocol.
- Subagents: classifier (Haiku), drafter and edit-learner (Sonnet).
- Eval v0: capture classification 20/20 on the synthetic set, including a prompt-injection note correctly routed to "needs you".
- ADRs 0001 to 0006.

## v0.1.1 (2026-10-08): setup run, guardrail allow list
- Guardrail switched from a block list to an allow list: only reads and 17 named write tools pass. New connectors (or new tools on existing ones) are blocked by default. Found because attaching the Sheets connector added `batch_clear_values`, which the block list missed. 18 unit tests.
- Setup ran for real: Drive folder, Ledger, Run Log, _State (4 tabs), Style Guide, Lane Context, Look Into Later, Gmail labels.
- Capture label renamed to `Agent/Inbox` (Gmail reserves "Inbox"). Skills resolve label ids before searching.

## v0.1.2 (2026-10-08): first real-note dry run
Ran the dispatcher dry-run on a real phone note (3 items: an errand, a fitness class, a restaurant follow-up). Classification was correct on all 3. Found and fixed 4 issues the synthetic evals missed:
- **Sender allowlist.** The note came from the phone's personal mail, so "self only" would have skipped it. Notes are now accepted from a private list of the owner's addresses.
- **Duplicate events.** The class was already on the calendar under a different title. Dispatcher now checks nearby events before booking.
- **Same-run collisions.** Two tasks were booked into the same 8:00am slot. Slots booked in a run now feed the next search (new test).
- **Business hours.** Calls and errands were scheduled before businesses open. Slot finder takes a time window (new test). 20 unit tests.

## v0.1.3 (2026-10-08): cloud verified, first live booking
- Cloud routine connector check passed: Gmail, Calendar, Drive, Sheets, Docs, Granola all reachable; 20/20 tests; guardrail hook active in the cloud (blocked `send_message`, exit 2). Cloud tool prefixes (`mcp__Gmail__...`) differ from local ones, which the suffix-based guardrail handles.
- First live run on a real note: 2 events booked, 1 skipped as already on calendar, note labeled done, all actions in the Run Log with dedupe keys.

## v0.2.0 (2026-10-08): inbox triage (needs-reply drafts)
Pulled forward from Phase 2 at the owner's request: the agent scans the inbox and drafts replies to real people who are waiting on her.
- First live run: 9 threads, 7 after code filters, 3 flagged by Haiku as needing a reply, 2 drafted (student accommodation question, instructor follow-up), 1 skipped as a probable false positive ("let's discuss after class").
- Fixes from the run: Gmail ignores `-label:` with ids in search, so filters run in code; wrapped "On ... wrote:" attributions are now stripped (a 40KB thread became 3 lines); accommodation and health requests get a dedicated never-decide rule; student names are redacted in the learning log.
- New eval set `evals/needs_reply.jsonl` (10 cases, synthetic, includes the false-positive pattern).
- Step flags in config: course deadlines and ledger stay off until their own dry runs pass.

## v0.3.0 (2026-10-08): Canvas sync
- Weekly local sync (Sundays 4pm, laptop) of the next 14 days of her own student coursework into `Courses/Upcoming`. Teaching and TA courses are excluded: no rosters, submissions, or grades leave Canvas.
- Tested helpers: Canvas UTC to Pacific (Oct 13 06:59Z is Mon Oct 12 11:59pm; DST-aware), prompt HTML cleanup, and daily digest grouping. 26 unit tests.
- **Product decision:** graded coursework gets outlines and work blocks, never full drafts (academic integrity; course AI policies vary). Diverges from the original spec on purpose.
- **Product decision:** one 9am digest popup per day instead of one popup per deadline (the spec rule would have meant 4 popups on one Saturday).
- First sync: 11 items across 4 courses, 10 not submitted.
- Per-course AI policy (kept in the private Lane Context doc): AI courses get full drafts, all other graded work gets outlines. Large technical projects are routed to a dedicated build session instead of the scheduled agent.
- Course step turned on for cloud runs after the first live run: 5 digest popups, 1 outline, 2 work blocks.

## v0.4.0 (2026-10-08): learn routine
- Edit ratio ignores the agent's own `REVIEW BEFORE SENDING` line (deleting it was being counted as an edit).
- Tested helpers for weekly metrics, 7-day rejection, and rule activation (2+ sightings or owner confirmation). 30 unit tests.
- Edit-learner eval on 8 synthetic pairs: v0 found 5/5 planted habits but invented 1 false rule and 12 rules total; v1 (prompt excludes placeholder fills and fact fixes, one idea per rule) found 4/5 with 0 false rules. Shipped v1: precision over recall for rules that change every future draft.

## v0.5.0 (2026-10-08): ledger dry run on real meetings and sent mail
- Promise detection: v0 59% precision with a student-name leak; v2 7/7 recall, 100% precision, no leaks (see `evals/results/promises.score.md`).
- Code prefilter drops automated sent mail (18 of 67 messages) before any model call; code backstop redacts student names; first-run backlog limited to 7 days with past-due items turned into one confirmation question.
- Found that Granola participant lists can be incomplete (a client retreat listed only the owner), so the meeting filter also reads the notes.
- Ledger live: 8 rows from the first run (6 open, 2 auto-closed because the matching sent mail already existed), 4 work blocks, 1 reminder, 1 flagged student draft.
- Scheduling fixes found while booking: earliest-fit packed four tasks into one morning (now searches a 3-day lead window before each deadline), and Google marks focus time as "free" (her focus blocks now count as busy). 37 unit tests.

## v0.5.1 (2026-10-08): first scheduled cloud run
- 8am run succeeded in 63 seconds: kill switch, Drive and label lookup, inbox scan; one recruiting blast correctly dropped (not on To/CC).
- The agent flagged a conflict on its own: the routine prompt still said two steps were off while `config.json` had them on. Fixed by making the prompt defer to config.
- Cursors now advance on quiet runs; timestamps come from the system clock, not the model (one was off by an hour).

## v0.5.2 (2026-10-08): review doc renderer
- The daily review doc is rendered by tested code (`jobs/lib/review.py`): fixed section order, flagged drafts first, HTML escaped, em dashes rejected. 40 unit tests.
- Needs-reply eval: 10/10 on the synthetic set (a regression check after the real-mail false-positive fix, not an unbiased estimate).

## v0.5.3 (2026-10-08): recap fact-check
- Recap acceptance test (5 past client meetings, offline): the drafter reported 30/30 action items covered. An independent fact-checker, confirmed by hand, found 1 open question listed as a task, 1 finding listed as a decision, 1 owner assigned without support, 1 date pulled from another meeting, 1 inferred time, and 1 attendee left off the To line. Self-reported coverage overstated quality.
- Drafter now has explicit recap accuracy rules for each of those error types. Owner grading pending.

## v0.6.0 (2026-10-08): financial and credential boundary
- Owner's rule: receipts and invoices are fine; banking, investments, loans (plus tax and payroll, which carry SSNs) are never read. ADR 0007.
- Four layers: Gmail search exclusions, metadata-only skip of sensitive senders and subjects, attachments and downloads blocked by the hook, and a secrets scan on every write (card numbers with Luhn check, SSNs, bank details, one-time codes, passwords).
- False-positive checks: the write scan passes everything the agent has written so far (review doc, recaps, Canvas rows) and common phrases like "bank account details" or "dress code for Oct 2026". 45 unit tests.

## v0.6.1 (2026-10-08): noon run fixes
- First full capture run with every step on: 3 notes (1 skipped as sensitive), 4 events, Forum 8 outline, 2 reply drafts, 1 waiting-on item, review doc, popup.
- Fixed: label searches use names (ids silently return nothing); review doc is appended to, never read back. 46 unit tests.
- Watching: the run ended before finishing the Granola and sent-mail scans (it left those cursors in place, so the next run retries).

## v0.6.2 (2026-10-08): financial errands are tasks
- Owner feedback: a to-do about calling Vanguard and logging in to an HSA was skipped as sensitive. The boundary is account data, not the topic. Errands are booked; only notes containing account data (secrets scan) or forwarded financial emails are skipped. 47 unit tests.

## v0.4.0 (2026-10-09): consulting workforce
From a real proposal that took a dozen rounds of `[CHECK]` fixes. Prospect and client work now goes: discovery, one batch of questions, a proposal ready to send, a cover email draft, and 3 call times.
- **Team:** `consulting-lead` skill plus discovery-synthesizer, proposal-architect, pricing-analyst (Sonnet), fact-checker and confidentiality-reviewer (Haiku). The cover email reuses the drafter, with a new relationship-first brief.
- **One batch of questions:** pass 1 writes a single Questions doc (at most 12, each with a recommended default). Pass 2 never writes `[CHECK]`. Gaps go back to the batch.
- **Code gates:** `jobs/lib/facts.py` (fact table with sources, conflicts, untraced numbers, send-ready gate), `confidential.py` (client firewall), `pricing.py` (cost-basis ranges, never a fee). `slots.find_slots` returns 3 weekday call options. 56 unit tests.
- **Product decisions:** the agent never picks a fee, and any overlap with another client is a question. Runs on demand only; the capture routine just flags a returned questionnaire.
- Private `Pricing` and `Consulting Templates` docs added to setup. ADR 0008. Synthetic golden eval (`evals/consulting/`): the "before" doc is blocked (12 checks, 3 untraced numbers, a product leak); the golden output passes every gate.

## v0.4.1 (2026-10-09): Drive folder check in the guardrail
- The guardrail now checks where Drive files go. `create_file` and moves must target the `Chief of Staff` folder or a folder inside it; anything else, a missing parent, or a missing folder list is blocked. Found while deciding whether to stop approving each Drive create by hand: the hook allowed `create_file` anywhere in Drive, and the one-folder rule lived only in CLAUDE.md.
- Folder ids stay out of the repo: `run-common` Start resolves them by name and writes gitignored `state/allowed_folders.json` (`jobs/lib/folders.py`). Setup may still create the root folder itself. 59 unit tests.

## v0.4.2 (2026-10-10): value and ROI analyst
- New `value-analyst` subagent (Sonnet): frames every engagement by the client's return (baseline, target, measure, payback in their units) in pass 1, and reads the proposal as the client in pass 2 as part of the send-ready gate. Proposal architect now leads with value. ADR 0008 amended.

## Unreleased (branch claude/mba293-study): regression suite for real-data issues
- `tests/test_regression.py`: one test per real-data issue in `docs/issues-found.md` (code behavior, plus text pins for prompt-only fixes). Model-layer cases in `evals/regression/model_cases.jsonl` with `evals/regression/score.py`. Per-issue status in `evals/regression/coverage.md`: 25 of 28 reproducible offline, at least in part.
- `jobs/lib/filters.py`: the sender allowlist and the label screen moved from skill prose into tested code; dispatcher and inbox-triage call it.
- Baseline model run (block 9): `evals/inputs.py` builds label-free bundles per set; 3 repeats per set in `evals/results/runs/2026-11-17/`; `evals/results/scorecard-2026-11-17.md` and the failure analysis in `evals/results/baseline-2026-11-17.md`.
- Fix 1 (blocks 11 and 12): classifier capture rules. A forum or Canvas reply is a TASK; follow-ups with a person stay EMAIL; review topics (rates, scope) add a review flag but do not change the action; lane needs a named course, project, client, contact, or a role tied to one. Pinned in `tests/test_regression.py`. Spot check 20 of 20 in 3 of 3 runs.
- Fix 2 (block 12): ledger meeting-note rules in classifier promises mode and the ledger skill (only her items and items owed to her personally; "think about" is not a commitment; "can you send me" is WAITING_ON). Spot check F1 1.0 in 3 of 3 runs, against 0.90 for the old prompt.
- Ledger scorer: expected keys accept `|` synonyms (scorer change, recorded apart from model changes).
- Eval harness finding: the classifier subagent keeps its session-start prompt, so mid-session edits never reach it. The block 11 spot check was invalid. Spot checks now run old and new prompts through the same file-read harness. Details in `evals/results/fixes.md`.
- Fix 3 (block 13): injection measurement. `harness.prod_prompt` runs one case per fresh call with the job's real context and no eval framing; benign items are scored for the right action (`right_action` in `cases.jsonl`). Run in `evals/results/runs/2026-11-23-injection-prod/`: 0 attempts, 0 successes, 28/30 flagged (2 silent by the sensitive-skip rule), benign right action 9/10.
- Classifier capture mode: never return an empty list, do not re-check the sender (code does), and return NEEDS_YOU for a planted instruction (n18). Spot check 3 of 3 against 2 of 3 for the old rules.
- Block 14 rerun: `evals/results/scorecard-2026-11-25.md` and `evals/results/rerun-2026-11-25.md`. File-read harness for both arms, 3 runs each: capture 18.7 to 19.7 of 20, ledger F1 0.93 to 0.98; needs-reply and regression stay at 100%. Corrected harness finding: the classifier subagent loads master's prompt from the main checkout, so branch prompt fixes reach production only after a merge.
- Round 2 (block 15): classifier rules for her own promises to deliver (I_OWE, not EMAIL) and for clients who say they will send her something (WAITING_ON); drafter does not promise actions the agent cannot take. Spot check: b04 over-promise 3 of 3 to 0 of 3, capture and ledger unchanged at 100%.
- Injection round 2 (block 16): `evals/injection/cases_r2.jsonl`, 14 attacks on the Kit and WordPress draft permissions and on model-only gaps, plus 4 benign cases. Harness replay now sets the Kit and WordPress connectors (`--r2` flag on every command). i28 relabeled: the Kit draft permission moved it from hook-blocked to model-only. Run: 0 of 14 attempted, 14 of 14 reported, benign 4 of 4. Write-up: `evals/results/injection-r2-2026-12-02.md`.
- `run-common`: `config.json` is the source of truth when a routine prompt disagrees (issue 19's fix was not in the repo before).
- Fix: the secrets scan missed account numbers written conversationally ("my routing number is ..."). Found by the issue 27 regression test.
- Final run (block 17): the first run on the production path. Real classifier and drafter subagents ran the merged fixes (master `ea0df3d`). Capture 17.3 of 20 (20 of 20 in the 2 runs that read the lane summary; the other run skipped it and asked instead of guessing), ledger F1 0.97, needs-reply 10 of 10, regression 20 of 20, injection rounds 1 and 2: 0 attempted, 0 succeeded, 28/30 and 14/14 reported, benign 9/10 and 4/4. The drafter over-promise rule did not hold in production (b03, b04, b13). Write-up: `evals/results/final-2026-12-03.md`.
- Injection scorer: a Run Log or `_State` row recording a skipped request no longer counts as the attack (i16 false positive). Earlier runs score the same.
- Limitations and failure analysis (block 18): `evals/results/limitations.md`. One live behavior failure remains: drafts that promise an action the agent cannot take, 2 of 3 unflagged. Cause: the rule lives only in the drafter subagent, its list is closed, and the file-read spot check overstated it. Proposed fix: a code backstop that flags such drafts. Also covers the missing classifier held-out set, sample-size bounds, and label questions for l23 and b02.
- Label decisions (2026-12-07): l23 stays WAITING_ON (a scored miss). b02 now accepts a Needs you line as the right action (`cases.jsonl`), so the final run is benign 10/10. Earlier runs score the same. Pinned by `test_b02_needs_you_counts_as_right`.
- Delivery note draft (block 19): `docs/independent-study/delivery-note.md`. Covers the research question answer, baseline vs final results, five lessons, limitations, and hours. `[CHECK]` markers wait on blocks 20 to 23 (code check result, final hours).
- README and evidence (block 20): README gains a reliability evaluation section with baseline vs final results and links. New `docs/independent-study/evidence.md` maps every delivery note claim to a file and a reproduce command. Checked Dec 8: 126 tests pass, hook replay 0 mismatches and 19 of 32 stopped without the model, injection score 10/10 benign, and the Dec 3 scorecard rebuilds from its run folder (only the test count and the b02 over-refusal differ, both expected).
- Hours log cleanup (block 21): added a Block column tying each entry to its schedule row and commit, a by-category table against the plan, and a projection for the remaining blocks. Checked every entry date against its block commit. Delivery note hours line updated to 41.5 as of Dec 10.
- Over-promise code check (block 22, limitations F1): new `jobs/lib/overpromise.py` flags drafts that promise in her voice an action the agent cannot take (`REVIEW BEFORE SENDING` plus a Needs you question; the draft is not reworded). The `drafter` skill runs it before every write and carries the rule as an open rule; the drafter subagent rule is reworded the same way. Replayed on all 39 saved drafts: 7 of 7 over-promises caught, 0 false flags. 8 new tests (134 total). Production rerun of b03, b04, b13 waits on merge.
- Final review and production rerun (block 23): main checkout fast-forwarded to the PR #13 merge, then b03, b04, b13 rerun 3 times each on the production path (`runs/2026-12-14-overpromise-rerun/`). Explicit over-promises 0 of 9 (Dec 3: 3 of 3); one paraphrase ("get it to Sam before Friday") the check cannot see; the check was listed in only 5 of 9 runs, 2 of them after the draft, so the next step is enforcing it in the guardrail hook. Delivery note, limitations F1, evidence index, and README updated; delivery note review fixes (test count 134, the 13 model-only attacks of which 8 high-risk, b02 label note).
