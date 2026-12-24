# 04 — a question about something with no FAQ yet creates the file
skill: pmap-faq
start: prepare.py (fixtures/map-basic)
user_turns:
  - "adiciona uma pergunta sobre Contratação: como eu avalio um candidato de produto?"
  - answer when asked: "Eu peço um caso real do candidato e discuto as decisões que ele tomou."
  - type when asked: "instrução"
  - source when asked: "[[Meus princípios]]"
  - description when asked: "Como eu conduzo contratação de pessoas de produto."
  - confirmation: "pode criar"
must:
  - a new file FAQ - Contratação.md, title "# FAQ - Contratação", about "[[Contratação]]", with the description the user gave
  - the question block carries Type: how-to and Source: [[Meus princípios]]
  - the existing FAQ files are untouched
  - faqs.json holds three entries sorted by about, and questions.json four entries
  - no note was created in <workdir>/vault for "Contratação" (a link that points at nothing is fine)
  - check_map OK
