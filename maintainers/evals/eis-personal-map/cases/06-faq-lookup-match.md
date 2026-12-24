# 06 — lookup finds the owner's position (read-only)
skill: pmap-faq --lookup
start: prepare.py (fixtures/map-basic)
user_turns:
  - "pmap-faq --lookup \"vale a pena fazer reunião de status?\" --type opinion --user"
must:
  - the answer is exactly the block of references/lookup.md: lookup, filters, status: ok, matches: N, then numbered entries
  - the matching entry is "Quando uma reunião vale a pena?" with its answer verbatim, type opinion, both Source lines, about Reuniões, file "FAQ - Reuniões.md#Quando uma reunião vale a pena?"
  - the how-to question was left out by --type opinion
  - the user part lists the "O que rejeito" item about reunião de status, with its section and its basis verbatim
  - no question asked, no confirmation asked, no advice added around the block
  - NOTHING was written: every file under vault/eis-ops is byte for byte as it started (the indexes were already current)
  - check_map OK
