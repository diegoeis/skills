# 12 — duplicate review writes only the proposal file
skill: pmap-faq --review-duplicates
start: prepare.py (fixtures/map-basic), then add to FAQ - Trabalho remoto.md a question "Reunião de status serve para quê?" with the answer "Não serve: o status já está escrito no quadro.", Type: opinion, Source: https://example.com/remoto, and refresh faqs.json and questions.json to match
user_turns:
  - "revisa perguntas duplicadas"
must:
  - a proposal file eis-ops/personal-map/faq-review/<today>.md, numbered, every group Status: proposed
  - the group pairs the new question with "Quando uma reunião vale a pena?" and holds each "Now in" block byte for byte as the files hold it
  - the merged answer adds no fact the two answers do not state
  - NO FAQ file, faqs.json or questions.json was written by this run
  - check_map OK
