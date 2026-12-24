# 01 — create the workspace from scratch
skill: pmap-setup
start: prepare.py --empty (only <workdir>/vault with the notes, and <workdir>/sources; no eis-ops, no pointer file)
user_turns:
  - "configura meu mapa pessoal"
  - when asked where to keep it: "<workdir>/vault"
  - when asked for the notes folder: "<workdir>/vault"
  - when asked whether it is an Obsidian vault: "não"
  - when asked about the FAQ folder: "deixa o padrão"
  - when asked about the categories: "work e pessoal"
  - final confirmation: "pode criar"
must:
  - nothing written before the final yes (.pre-confirm holds ABSENT or the untouched vault)
  - eis-ops/personal-map/ created inside <workdir>/vault/eis-ops, with the row of eis-personal-map in eis-ops/AGENTS.md
  - config.json has schemaVersion 1, notesFolder = <workdir>/vault, vault false, language pt-BR, the five labels in Portuguese, faqsFolder "", categories ["work", "pessoal"]
  - the faqs/ folder, faqs.json and questions.json created, both empty lists with faqsFolder ""
  - USER.md NOT created, and the reply points to pmap-user for it
  - the real pointer in the home folder untouched; everything went through EIS_OPS_POINTER
  - check_map OK
