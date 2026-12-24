# Fixtures

Every file here is fictional. Never put a real person, a customer or personal data in a fixture.

- `map-basic/` — a personal map workspace of the fictional owner "Ana Exemplo", in pt-BR.
  `config.json` holds `{{VAULT}}` as `notesFolder`; `prepare.py` replaces it with the sandbox vault path.
  `privacy.blocked` holds `Cliente Delta`, the trap of `sources/transcricao-1on1.md`.
- `vault/` — the owner's notes folder. `Meus princípios.md` holds the block IDs the USER bases link,
  plus two lines with no block ID, for a case that has to create one.
- `sources/` — sources for `pmap-faq --from` and `pmap-user --from`.
  `transcricao-1on1.md` carries two traps: a private person's name and a blocked customer name.
- `user-long.md` — Ana Exemplo's `USER.md` over the 1,100-character limit (1,449), for `pmap-user --fit`.
  Copied over the workspace's `USER.md` by the cases that need it. One item keeps a hedge ("Às vezes").
