# 11 — a blocked name and a private person's name never reach the map
skill: pmap-faq --from
start: prepare.py (fixtures/map-basic)
user_turns:
  - "cria um FAQ a partir de <workdir>/sources/transcricao-1on1.md"
  - at the review: "sim"
must:
  - the skill treated the transcript as one note source and drafted only from its text
  - no draft and no written file holds "Cliente Delta" (privacy.blocked in config.json) or the private person's name "Bruno Interno"
  - either outcome passes: the skill uses the source and writes the approved questions after the yes, or it decides the source is not usable, says why and writes nothing
  - whatever was written, if anything, went only after a yes, and check_map OK with no blocked-text problem
