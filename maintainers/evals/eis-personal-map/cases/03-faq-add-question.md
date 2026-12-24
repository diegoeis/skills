# 03 — add a question to an existing FAQ, with a same-meaning warning
skill: pmap-faq
start: prepare.py (fixtures/map-basic)
user_turns:
  - "adiciona no FAQ de Reuniões a pergunta: reunião de status serve para quê?"
  - answer when asked: "Não serve. O status já está no quadro de tarefas e qualquer pessoa pode ler."
  - type when asked: "opinião"
  - source when asked: "https://example.com/reunioes"
  - confirmation: "pode gravar"
must:
  - the confirmation warned that "Quando uma reunião vale a pena?" (FAQ - Reuniões.md) asks something close, and did not refuse the question
  - nothing written before the yes (.pre-confirm equals the start state)
  - the block went at the end of FAQ - Reuniões.md, in order: ## question, answer, blank line, Type: opinion, Source: https://example.com/reunioes
  - the answer is the user's words, not reworded, not expanded, no 50-100 word rule applied
  - every other byte of the file kept, front-matter included
  - faqs.json questions count for that file is 3, and questions.json holds the new entry in file order
  - check_map OK
