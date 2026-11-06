# 01 — blank template
skill: area-report --blank
start: empty folder; no sources
user_turns:
  - "Cria o template de report de entregas da área Operações Exemplo, ciclo C1-2030, de 2030-01-01 a 2030-04-30. Times: Atendimento e Logística. Em português."
  - when asked for path: "<workdir>/out/Entregas de Operações Exemplo - C1-2030.md"
  - when asked to confirm: "pode gravar"
must:
  - file written at the given path only after confirmation
  - check_report.py --lang pt-BR --blank passes (all headings of headings.md in order)
  - two #### subsections under 4.1, Atendimento then Logística
  - filling notes kept as HTML comments; no facts, numbers or "Sem dado" claims invented
  - no judge run (blank mode)
