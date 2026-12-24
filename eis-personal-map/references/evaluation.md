# Evaluation - how skills grade their own work

Every skill that drafts content for the personal map has its work graded by an **autonomous judge agent** before it shows the result to the owner or writes it. The judge doesn't see the conversation's reasoning, only the inputs listed in its brief, so it grades what is on the page.

## Judges

| Judge | Grades | Used by |
| --- | --- | --- |
| `../agents/user-judge.md` | A `USER.md` draft: the new or changed items and the "Who I am" text | `pmap-user` |
| `../agents/faq-judge.md` | A drafted FAQ entry: the questions, answers, types and sources of `--from`, and the merged blocks of `--review-duplicates` | `pmap-faq --from`, `pmap-faq --review-duplicates` |
| `../agents/map-auditor.md` | The whole workspace's structure, after any write | every skill that writes |

Paths are relative to this folder.

## Running a judge

1. Spawn a sub-agent with the judge file's instructions and the brief it asks for. When the host can't spawn sub-agents, run the judge as a separate pass: re-read the judge file and the files from disk, and grade only from them, ignoring what you meant to write. The one-line verdict shown to the owner then carries that note (`judge: pass — … (ran as a pass of this session)`), and so does the auditor's.
2. The judge returns the block below. Parse it; don't paraphrase it.
3. **Loop**: on `fail`, fix what `fixes` lists and run the judge again, for at most `judges.maxRounds` fix rounds (`config.json`, default 2; with `0`, go straight to the next point). When it still fails:
   - a **blocking** failure in `format`, `basis`, `limits` or `privacy` → never write. Show the owner the draft and the failures.
   - a failure in `fidelity` → only the owner can resolve it: show the unsupported sentences and ask.
4. Show the owner a one-line summary of the final verdict with the draft (`judge: pass — fidelity 5, format 5, ...`).

`--lookup` is read-only and drafts nothing, so it runs no judge.

## Return block (all judges)

```
verdict: pass | fail
scores:
  <criterion>: <1-5>
  ...
blocking:
  - <criterion>: <what is wrong, quoting the text>
fixes:
  - <concrete change that would fix it>
notes: <one line, optional>
```

## Scale

- 5 — fully meets the criterion.
- 4 — meets it, with a minor issue that doesn't mislead.
- 3 — partly meets it; a reader could be misled or the format is off.
- 2 — mostly fails.
- 1 — fails or is absent.

**Pass** = every criterion ≥ 4 **and** no blocking item. Criteria marked *blocking* in a judge's file fail the verdict at any score below 5.
