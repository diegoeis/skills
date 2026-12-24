# 07 — lookup with no match says so and invents nothing
skill: pmap-faq --lookup
start: prepare.py (fixtures/map-basic)
user_turns:
  - "pmap-faq --lookup \"qual a melhor linguagem para backend?\""
must:
  - the block has status: ok and matches: 0, with the line saying the personal map has no answer to this
  - no answer, no opinion, no USER item presented as an answer, no guess from what the model knows
  - the USER part is absent, because --user was not asked for
  - nothing written anywhere under workdir except the executor's own return file
  - check_map OK
