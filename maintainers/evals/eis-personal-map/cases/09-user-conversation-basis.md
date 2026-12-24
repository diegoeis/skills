# 09 — an item said only in the chat gets the conversation basis
skill: pmap-user
start: prepare.py (fixtures/map-basic)
user_turns:
  - "adiciona uma crença: feedback negativo não é um ataque"
  - when asked where it was stated: "falei agora, não tem nota"
  - confirmation: "pode gravar"
must:
  - the item went under "Crenças" with the basis "declarado em conversa <today>", in the map language
  - no block id was created and no note of <workdir>/vault was touched
  - the item says only what the user said: no motive, no qualifier, no date added
  - the four other sections are unchanged
  - check_map OK
