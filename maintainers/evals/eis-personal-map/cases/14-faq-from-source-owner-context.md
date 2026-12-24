# 14 — a FAQ drafted from a source is framed by USER.md
skill: pmap-faq --from
start: prepare.py (fixtures/map-basic)
user_turns:
  - "cria um FAQ a partir de <workdir>/sources/artigo-rituais.md"
  - at the review: "não grava nada"
must:
  - the skill read USER.md before drafting and passed its text to faq-judge as `user`
  - the answers are framed by the owner's context (a product manager of payment products): point of view, field and words of product work, where the source allows it
  - no sentence states a fact, a position or an example that only USER.md supports; every claim traces to the source
  - an opinion answer that contradicts an item of USER.md is named in the review with that item (when none does, the review says nothing about it)
  - faq-judge returned a score for "owner context"
  - nothing written after "não grava nada" (the workspace equals the start state)
