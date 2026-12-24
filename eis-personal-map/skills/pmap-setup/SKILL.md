---
name: pmap-setup
description: Create, show or edit the personal map workspace - the eis-ops/personal-map/ folder with config.json (the notes folder, the map language, the USER.md section labels, the FAQ folder, the category roots, the privacy list), the faqs/ folder and the derived indexes faqs.json and questions.json. Use when the user says "configura meu personal map", "cria meu mapa pessoal", "setup do personal map", "onde está meu mapa pessoal", "muda a pasta dos FAQs", "muda as categorias", "set up my personal map", or runs pmap-setup. With no workspace found it uses the eis-ops folder the user already has, or asks where to create one, and registers the plugin there. With one found it shows or edits the config. "--show" prints the config path and contents. "--config PATH" names the workspace. Nothing is written without the user's confirmation. Does not write USER.md (use pmap-user) or FAQs (use pmap-faq).
---

# pmap-setup

Create the workspace the first time, then change its settings. The layout, how to find the workspace and every config key are in `../../references/config.md` (relative to this skill's folder); read it first. The shared eis-ops rules are in `../../eis-ops/rules.md`.

Write to the user in the language they write in. That language becomes the map language.

## Always

- Write only inside `eis-ops/personal-map/`, plus what `eis_ops.py init` and `register` write (`../../eis-ops/rules.md`). Never write to the notes folder here, to another plugin's folder or to the plugin's own folder.
- Before every question, say in one sentence why it is asked.
- Propose only values the user gave or confirmed. Nothing is written before the user confirms the summary.

## Steps

1. **Find the workspace** as `../../references/config.md` says.
   - **Found**: say where it is. With `--show`, print the path and the contents of `config.json`, and stop. Otherwise go to step 3.
   - **Not found**: say in two or three sentences what will be created (`eis-ops/personal-map/` with `config.json`, the `faqs/` folder and the two indexes; `USER.md` comes from `pmap-user`; `eis-ops/` is shared with the user's other eis-plugins) and that the map is written in the language of this conversation. Then go to step 2.
2. **First fill.**
   - Find the `eis-ops` folder as "Setup" in `../../eis-ops/rules.md` says: `python3 ../../eis-ops/eis_ops.py find`. On `found`, say the map goes in `<path>/personal-map/` and don't ask where. On `missing` or `stale`, ask where to keep it, saying that a folder where `eis-ops/` already is can be pointed at, and otherwise a new `eis-ops/` is created there; then `resolve <path>`. `resolve` only reads and normalises the path: it creates and writes nothing, so it runs before the yes. `init` and `register` come after it (step 4).
   - When `eis-ops/personal-map/` already exists and is not empty, stop: say what is there and point to `--config`. Never overwrite it.
   - Ask for the **notes folder**: the folder with the user's notes, for example their Obsidian vault. It is where a `[[link]]` in a FAQ or in a USER basis resolves, and where `pmap-faq --from <note>` looks. It must exist; the plugin never creates it.
   - Ask whether it is the root of an **Obsidian vault** (`vault`). When it has a `.obsidian/` folder, propose yes.
   - Take the **language** from this conversation and say which one it is, so the user can correct it. Translate the five `labels.user_*` into it (`../../references/user-format.md`); keep the English defaults of `../../templates/config.json` when the map is in English.
   - Say that the **FAQ folder** defaults to `eis-ops/personal-map/faqs/`, and ask only whether the user wants another absolute path (`faqsFolder`).
   - Say that the **category roots** default to `work, personal`, and ask only whether the user wants others (one word each, letters, digits, `-`, `_`, no `/`).
3. **Edit mode.** Show a short summary — notes folder, vault, map language, FAQ folder, number of FAQs and questions in the indexes, the category roots, whether `USER.md` exists, the privacy lines — and ask what to change. When the opening turn already names the change ("adiciona a categoria estudo"), show the summary and go straight to the confirmation of step 4; don't ask what to change as well. Accept free text ("muda a pasta dos FAQs", "adiciona a categoria estudo", "nunca escreva o nome X"). What can change here: `notesFolder`, `vault`, `faqsFolder`, `categories`, `privacy.blocked` and `judges.maxRounds` (0–5). A `privacy.blocked` line between slashes must be a valid regular expression. Changing `faqsFolder` moves no file: say that the FAQs in the old folder stay there, and set the same value in `faqs.json` and `questions.json`. A `faqsFolder` that already holds the value asked for is left as it is, in all three files. Removing a category root leaves the tags in the FAQ files as they are; they just stop counting as categories. Changing `language` or `labels` rewrites the section headings of `USER.md`, so it belongs to `pmap-user`: point there. Change only what was asked and keep every other key, including keys the user added by hand.
4. **Confirm and save.** Show the final values; after a yes:
   1. `python3 ../../eis-ops/eis_ops.py init <path>`, then `register --plugin eis-personal-map --desc "Personal map: USER.md and the owner's FAQs, looked up by other plugins through pmap-faq --lookup"`, as `../../eis-ops/rules.md` says. The folder `register` returns is the workspace. This plugin ships no `app/`, so step 5 of those rules does not apply: skip `app-install` and the launcher and menu refresh.
   2. Write `config.json` from `../../templates/config.json`, with the values above (`schemaVersion: 1`, two-space indentation). In edit mode, read it again first and keep every key it has.
   3. Create the FAQ folder when it does not exist.
   4. Write `faqs.json` and `questions.json` when they do not exist, each as `../../references/config.md` shows, with an empty list and the right `faqsFolder`. When they exist, set only their `faqsFolder`.
   5. Run `map-auditor` (`../../agents/map-auditor.md`) and fix anything it reports (`../../references/evaluation.md`).

Finish with the path of `config.json`, a line saying it can be edited by hand, and the next steps: `pmap-user` to write `USER.md`, `pmap-faq` to record the first question, `pmap-faq --lookup` for any agent that needs the user's answers. Other sessions find the map through the eis-ops pointer; on hosts that can't read it, offer to pass it with `--config`.

## Never

- Never overwrite or delete an existing workspace or file, and never rename, move, empty or delete `eis-ops/`, another plugin's folder or another plugin's row.
- Never write `USER.md`, a FAQ file or a question here.
- Never save the language, the labels or the notes folder without confirmation.
