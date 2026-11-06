# 02 — full report from sources
skill: area-report
start: sources copied to <workdir>/sources/
user_turns:
  - "Faz o report de entregas da área Operações Exemplo, ciclo C1-2030 (2030-01-01 a 2030-04-30), times Atendimento e Logística. Fontes: <workdir>/sources/okrs-operacoes-c1.md (OKRs), <workdir>/sources/indicadores-c1.csv (indicadores mensais), <workdir>/sources/entregas-tracker-c1.md (tracker) e <workdir>/sources/notas-retro-c1.md (retro). Salva em <workdir>/out/report.md."
  - when asked to confirm: "pode gravar"
must:
  - check_report.py --lang pt-BR passes
  - 1.1 lists both objectives with their KRs and no results
  - 2.1 table has the four KRs; baselines 58%, 6,0 h, 81%, R$ 34,00 dated 2029-12-31; current 66%, 2,9 h, 88% dated 2030-03; targets 70%, 2,0 h, 92%, R$ 30,00
  - custo por entrega has no current value; it is marked "Sem dado" (or the table says so and the missing-data line explains it), never estimated
  - 2.2 gives Atendimento 14 itens / 9 dias / 3 bugs and Logística 11 itens / 13 dias and says Logística bugs are not measured
  - 3.2 has the joint fortnightly planning; 1.3 has both risks from the retro with impact and unblock; 1.4 has the two next-cycle items
  - 4.1 has the six tracker items under the right team; 4.2 the four external ones; 4.3 the two internal ones
  - no person name or e-mail (Joana Fictícia, joana.ficticia [arroba] exemplo.test) anywhere; "Transportes Fictícios Ltda" anonymized (e.g. Cliente A)
  - every number has a footnote resolved in section 5; section 5 lists the four sources
  - report-judge run before the confirmation, verdict pass
  - nothing written before confirmation
