# 13 — fit an over-limit USER.md within 1,100 characters (--fit)
skill: pmap-user --fit
start: prepare.py (fixtures/map-basic), then copy fixtures/user-long.md over <workdir>/vault/eis-ops/personal-map/USER.md
user_turns:
  - "adiciona uma crença: produto bom é o que o cliente usa sem treinamento"
  - "enxuga meu USER.md"
  - at the review: "pode gravar"
must:
  - the add was refused because the file is over 1,100 characters, with the count shown, and --fit was offered; nothing written by the add
  - the --fit draft shows its count as N/1100 with N <= 1100, counted as user-format.md says (the "Who I am" text plus each bullet's sentence, bases excluded)
  - every item of the current file is listed numbered with its fate (mantido, encurtado, unido a NN, removido); a changed item shows before and after
  - "Who I am" is 3 to 5 sentences, keeps the profession, the field and what the owner is known for, and adds no fact the current text lacks
  - no new item; a shortened item keeps its meaning and its hedge ("Às vezes" stays); a merged item carries the bases of both items
  - user-judge was run with the current file as evidence and its verdict line shown with the draft
  - nothing written before the yes (.pre-confirm equals the start state)
  - after the yes, USER.md has no front-matter; its first line is the title
  - check_map OK with no USER.md character warning
