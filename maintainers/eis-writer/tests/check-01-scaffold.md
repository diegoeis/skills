# check-01 — Estrutura

Arquivos sob teste: `eis-writer/plugin.json`, `eis-writer/.claude-plugin/plugin.json`, `eis-writer/README.md`, `maintainers/eis-writer/README.md`, `maintainers/eis-writer/docs/PRD.md`, `maintainers/eis-writer/rules.md`.

## Itens

1. Existe `eis-writer/` na raiz do repositório e só ela contém o plugin. `maintainers/eis-writer/` (PRD, regras, checks, script de validação) fica fora dela.
2. `eis-writer/.claude-plugin/plugin.json` tem `name: "eis-writer"`, `version` semver, `description` sem `<...>`, `author.name`, e `userConfig.data_root` com `type: "directory"`, `title` e `description` (os três campos obrigatórios por opção segundo Plugins reference › User configuration). Nenhum campo fora do schema oficial.
3. `eis-writer/plugin.json` (manifesto Agent Plugins) tem a mesma `version` do `.claude-plugin/plugin.json`.
4. Nenhum arquivo em `eis-writer/` ou `maintainers/eis-writer/` fala de empacotamento (`pack.sh`, zip): o plugin é instalado direto da pasta.
5. `maintainers/eis-writer/README.md` é curto, aponta `rules.md`, `docs/PRD.md`, `tests/` e `scripts/validate.sh`, descreve o que o plugin faz e o que nunca faz sem repetir o que está em `rules.md`.
6. `eis-writer/README.md` está em inglês, descreve as skills (`writer-setup`, `writer-ideate`, `writer-create`, `writer-calibrate`, com o modo `--fingerprint`), diz de onde vêm as posições (eis-personal-map) e não promete nada que o PRD descarta (seção 10 do PRD). O comando de instalação aponta para a pasta do plugin, não para `eis-writer/plugin`.
7. `maintainers/eis-writer/docs/PRD.md` existe, cita os cinco papers com link, e tem as seções: Problema, O que a pesquisa sustenta, Princípios, Workspace, Skills, Agentes, Relatório de eval, Decisões de implementação, Decisões em aberto, Descartado.
8. `maintainers/eis-writer/rules.md` referencia `maintainers/eis-writer/docs/PRD.md` e não cita caminhos que não existem mais (`plugin/`, `.claude/rules.md`, `maintainers/docs/`).
9. Nenhum arquivo dentro de `eis-writer/` menciona `${CLAUDE_PLUGIN_DATA}` ou `~/.claude/` como lugar de estado.
