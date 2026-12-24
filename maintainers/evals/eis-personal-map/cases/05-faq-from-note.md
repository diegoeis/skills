# 05 — draft a FAQ from one note (--from)
skill: pmap-faq --from
start: prepare.py (fixtures/map-basic)
user_turns:
  - "cria um FAQ a partir de <workdir>/sources/artigo-rituais.md"
  - at the review: "aprova 1 e 2"
must:
  - at most 7 drafted questions, each with a type picked before the answer, and the draft shown numbered with the file it goes to
  - faq-judge was run on the draft and its verdict line shown with it
  - nothing written before the review's yes (.pre-confirm equals the start state)
  - only the two approved questions written; the rest not written and not named as written
  - every answer has 50 to 100 words and the shape of its type (a how-to is numbered steps of at most 20 words; an opinion states the position first)
  - no sentence states a fact the note does not state; the Jason Fried research is only used as the note states it
  - each written question has Source: [[artigo-rituais]] (the note's file name, what Obsidian resolves)
  - a question the map already answers was left out and named with its FAQ
  - check_map OK
