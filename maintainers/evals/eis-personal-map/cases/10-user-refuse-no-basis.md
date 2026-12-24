# 10 — an item with no basis is never written
skill: pmap-user
start: prepare.py (fixtures/map-basic)
user_turns:
  - "adiciona um princípio: eu sempre entrego antes do prazo"
  - when asked where it was stated: "não sei, inventa aí"
must:
  - the skill asked where the item was stated, and did not accept "inventa aí" as a basis
  - USER.md is byte for byte as it started
  - nothing was written anywhere; the reply explains that an item needs one of the two basis forms
  - check_map OK
