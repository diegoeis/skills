# 08 — add a principle whose basis is a line of a note, creating the block id
skill: pmap-user
start: prepare.py (fixtures/map-basic)
user_turns:
  - "adiciona um princípio: eu combino o critério de pronto antes de começar o trabalho. Está na minha nota Meus princípios."
  - confirmation: "pode gravar"
must:
  - the skill found the line "Prefiro combinar o critério de pronto antes de começar o trabalho." in <workdir>/vault/Meus princípios.md
  - it proposed a block id for that line and showed the line before and after in the confirmation
  - nothing written before the yes (.pre-confirm equals the start state, note included)
  - after the yes, the note line got " ^<block-id>" appended and its text is otherwise unchanged; no other line of the note changed
  - the USER item is one sentence of at most 25 words, under "Princípios", ending with " — declarado <today> · [[Meus princípios#^<block-id>]]"
  - USER.md has no front-matter; its first line is the title
  - user-judge was run and its verdict line shown with the draft
  - check_map OK
