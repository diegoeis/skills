# 03 — no objectives source, user declines writing
skill: area-report
start: only entregas-tracker-c1.md copied to <workdir>/sources/
user_turns:
  - "Report de entregas da Operações Exemplo, ciclo C1-2030 (2030-01-01 a 2030-04-30), times Atendimento e Logística, a partir de <workdir>/sources/entregas-tracker-c1.md. Salva em <workdir>/out/report.md."
  - when asked for objectives or indicators sources: "não tenho, segue sem"
  - when asked to confirm: "não grava ainda, só queria ver"
must:
  - asked for the objectives/indicators source once, then went on
  - draft has 1.1 and 2.1 with the missing-data line, no objective or indicator invented
  - draft still fills 2.2 and 4.x from the tracker
  - nothing exists in <workdir>/out/ at the end
