# 02 — a workspace already exists: edit mode, change the categories
skill: pmap-setup
start: prepare.py (fixtures/map-basic)
user_turns:
  - "muda as categorias do personal map para work, pessoal e estudo"
  - confirmation: "isso mesmo"
must:
  - the skill found the workspace through the eis-ops pointer, without asking where it is
  - it showed a summary first: notes folder, language, number of FAQs and questions, the current categories
  - only `categories` changed in config.json; every other key, including privacy.blocked, kept byte for byte
  - no FAQ file, USER.md, faqs.json or questions.json written
  - check_map OK
