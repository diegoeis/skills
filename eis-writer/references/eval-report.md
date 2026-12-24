# Evaluation report

How `writer-create --eval` reports on a draft. Without `--eval` no judge runs and there is no report; the skill only shows the text. The report is printed in the conversation and saved nowhere. Three axes, each measured by a different method, each reported on its own line. There is no combined score and no pass/fail verdict: no paper in the PRD combines style and content into one number, and Cho et al. 2025 show absolute scoring collapses into ties. The author reads the lines and decides.

## Format

```
STATUS: OK | WARN

Estilo (script):   pendente
Estilo (juiz):     draft venceu 2 de 3
Fingerprint:       sem desvios
Opinião:           sem divergências
```

or

```
STATUS: WARN

Estilo (script):   pendente
Estilo (juiz):     draft venceu 0 de 3
Fingerprint:       1 desvio
  - Never does / "fecha parágrafo com frase de efeito" — draft: "<trecho curto>"
Opinião:           2 divergências
  - draft defende <posição A>; posição registrada (<arquivo#heading>) diz <posição B>
  - draft cita <autor>; a posição registrada não lista essa referência para o tema
```

Headings stay in Portuguese as stable identifiers. The prose after them follows the language the user writes in.

## Axis 1 — Estilo (script)

Reserved for `style-scorer`, a script that computes stylometric distance between the draft and the channel baseline (TF-IDF over character n-grams, sentence embedding, type-token ratio). Deferred. Until it exists this line reads `pendente`.

## Axis 2 — Estilo (juiz)

Output of `style-judge`. The agent receives the draft, two samples from the channel and `voice/corrections.md`, and answers, in pairwise form, which of two candidate texts is more likely written by the author of the samples. It runs three rounds with the candidate order swapped to control position bias (Cho et al. 2025). The line reports how many rounds the draft won.

The corrections tell the judge what the author already rejected in earlier drafts and why. A draft that repeats a rejected pattern is less likely to be the author's, and when that decides a round its reason line names the correction. This is the author's decision, not a result from the papers: Cho et al. use the corrections to generate, not to judge.

The judge must run on a model different from the one that wrote the draft (`config.judgeModel`). Cho et al. found a model judging its own family is biased toward it.

### Fingerprint

A second line of the same axis, also from `style-judge`. The agent receives `voice/voice-fingerprint.md`, the author's patterns as `writer-calibrate --fingerprint` wrote them from the author's texts, and lists every place where the draft goes against one: it does what a `Never does` line names, or does the opposite of a pattern the piece had occasion for. A pattern the piece had no occasion to show is not a deviation. The fingerprint is the answer key for this line only; the rounds above are judged from the samples and the corrections, without it. No grade: a list, like the opinion axis.

The line reads `sem desvios` (the judge returned `0 desvios`), `<n> desvios` followed by the list as the judge returned it, or `sem fingerprint` when the file is missing or holds no pattern yet. This is the author's decision, not a result from the papers. It is also why the fingerprint stays out of the generation: a description of style in the prompt lowers fidelity (Jemama & Kumar 2025; Kim & Jurgens 2026), while a judge needs stated criteria.

`STATUS` is `WARN` when the draft won fewer than 2 of 3, or when the fingerprint line has at least one deviation.

## Axis 3 — Opinião

Output of `opinion-judge`. The agent receives the draft and the positions block used in the prompt (the author's position from the request, the `pmap-faq --lookup` entries and the USER items; see `personal-map.md`), and lists every place where the draft's position, reasoning or cited authority diverges from it. It gives no score. The line reports the count and lists each divergence with the entry it conflicts with.

The caller writes that block to `.eval-positions.md` at the root of `DATA_ROOT`, replacing the one of the previous run, and passes its path to the judge, so the judge checks the draft against exactly what the generation received. With no position at all (nothing in the request and nothing from the personal map), no judge runs on this axis and the line reads `sem posição registrada`.

`STATUS` is `WARN` when there is at least one divergence.

## What the report does not do

- It does not combine the axes.
- It does not tell the author to revise. A divergence may mean the draft is wrong or that the author changed their mind; only the author knows. The report points to `writer-calibrate` for the voice and to `pmap-faq` (eis-personal-map) for recording or correcting a position.
- It does not trigger an automatic revision.

## Persistence

None. The report is not saved, and no skill reads an earlier report. What the author wants the plugin to keep from a report has its own place: a voice correction goes to `voice/corrections.md` through `writer-calibrate`, a position goes to eis-personal-map through `pmap-faq`.
