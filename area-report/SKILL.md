---
name: area-report
description: Write a cycle delivery report for any area (product, sales, operations, customer success...) from the sources the user gives. Fixed structure - summary (cycle objectives, wins, risks and blockers, next priorities), numbers of the period (key indicators against baseline and target, team performance), how the area worked, deliveries by team and by audience (external and internal clients), and sources. Every number and delivery is cited; missing data is marked, never invented. Use when the user asks for "report de entregas", "relatório do ciclo", "entregas da área", "report do quadrimestre", "cycle report", "area delivery report", or runs area-report. "--blank" writes only the empty template with filling notes. "--update PATH" adds facts from new sources to an existing report. Writes only after the user confirms.
author: Diego Eis
---

# area-report

One report per area per cycle, built on `templates/area-report.md` (read it first: its HTML comments say what each section holds) and the headings of `references/headings.md`. The structure is fixed: the same sections, in the same order and numbering, for every area. Only the names in braces, the language and the team subsections under 4.1 change.

## 0. Inputs

Ask in one message only for what is missing:

- **area** and its teams or fronts;
- **cycle** name and **period** (start and end dates);
- **sources**: files, folders, links or connected tools (tracker, BI, docs, chat), and what each one holds. At least one source of cycle objectives and one of indicators or deliveries; when the user has none of one kind, go on and mark those sections as missing data;
- **output path**. Default: the report title from `headings.md` as the file name, in the current folder;
- **language**. Default: the language of the user's request.

With `--blank`, ask only for area, teams, cycle, period, language and path.

## 1. Read the sources

Read every source given, in full. Don't look for other sources; the one exception is a link or file that a given source points to, followed one level. In connected tools, query only the cycle period and the area's teams.

Before writing any prose, build a **fact list** in a scratch file (never in the report): one line per fact with the statement, the number when there is one, the date it refers to, and where it came from (path or link plus the location inside: section, row, query). Every sentence of the report comes from this list.

## 2. Fill the report

Fill sections 2 to 5 first, then section 1, which only summarizes them.

- **Citations.** Every number and every delivery carries its source: a footnote `[^n]` whose text, in section 5, names the source and the location. A number you derived (a variation, a total) says so in the footnote with the formula and the sourced numbers it used.
- **Missing data.** Keep the heading and write the missing-data line of `headings.md` (`> Sem dado: ...` in pt-BR), saying what is missing and which source would answer it. Never estimate, extrapolate, round up or fill a gap with a plausible number.
- **2.1 Key indicators.** One table: indicator, baseline (with date), current (with date), target, trend. Trend (↑ ↓ →) only when there are two dated readings (the baseline counts as one). Below it, 2–5 lines on what moved and why, only as the sources explain it.
- **2.2 Team performance.** Per team, the flow numbers the sources have (items delivered, lead time, cycle time, work in progress, bugs). Use the same metrics for every team when possible and say when a team lacks one.
- **3.1 Initiatives.** What the area did to move the objectives. Tie an initiative to an objective of 1.1 only when a source makes the link; otherwise list it without one.
- **3.2 Changes in how we work.** Process, rituals, tools, team structure.
- **4.1 Deliveries by team.** One `####` subsection per team, in the order the user gave. One line per delivery: what, for whom, effect when measured, source.
- **4.2 External clients / 4.3 Internal clients.** The deliveries that reached customers / internal teams, one line each, pointing to the team in 4.1. They show the audience; they add no new facts.
- **5. Sources and method.** Each source: what it gave, its cut-off date, known limits (partial month, sample, manual count). Then the footnotes.
- **1.1 Cycle objectives.** One subitem per objective: what the area is trying to solve or achieve and its key results, in 1–3 lines. No results here: this reminds the reader of the goal.
- **1.2 Wins and progress / 1.3 Risks and blockers / 1.4 Next priorities.** A quick read of the whole report, 3–6 bullets each at most: wins sum up sections 2 and 4; each risk says its impact and what would unblock it, as the source states it (no unblock in the source → say none is known); next priorities come from the sources and tie to an objective when they can. The summary states no fact that sections 2–4 don't hold (next priorities still need a source), and a number repeated in it repeats its footnote.
- **Privacy.** No data that identifies a person: names, e-mails, phone numbers, document numbers. Refer to roles or teams. Customer companies are anonymized (`Cliente A`, `Cliente B`, in the report language) unless the user says the report may name them.
- **Style.** Plain, short sentences. Numbers over adjectives. No section left without content: a section with nothing in the sources gets the missing-data line.

## 3. Judge

Run the judge in `references/report-judge.md` (as a sub-agent when the host can; otherwise as a separate pass that re-reads the files) with the draft, the fact list, the source list and the path of `headings.md`. Fix every blocking finding and judge again, at most 2 rounds. When it still fails, show its findings to the user together with the draft.

## 4. Confirm and write

Show the user the path, the draft (for a long report: each section's first lines) and the list of missing-data sections. Write only after the user confirms. When the file exists and this is not `--update`, ask whether to overwrite it or use another name. Write exactly the draft the user confirmed. Any change after that (a fix you spotted, a reworded line) goes back through the judge, is shown as before → after and needs a new confirmation. After writing, give the path and the missing-data list again.

## --update PATH

Read the existing report and the new sources. Keep every line already there. Add the new facts to their sections; in 2.1, replace the current value and its date and move the old one into the reading below the table ("era X em <data>"). Revise the summary to match. Add the new sources and footnotes to section 5. Judge (step 3), show what changed as before → after, and write only after confirmation.

## --blank

Copy the template with the area, cycle, period and language filled in, the headings in the report language, one `####` subsection per team under 4.1 and the filling notes kept as HTML comments, translated into the report language. The period in the title is `<start> – <end>` as the user gave it. No facts, no judge and no missing-data list (every section is still to be filled). Confirm and write as in step 4.

## Never

- Invent, estimate or round a number that is not in a source, or write a derived number without its formula in the footnote.
- Write the report before the user confirms, or change a written report without a new confirmation.
- Change, rename, reorder or drop a section; an empty section gets the missing-data line.
- Put in the summary a fact that sections 2–4 don't hold.
- Name a person or, without the user's permission, a customer company.
- Read sources the user didn't give, beyond one level of links from a given source.
