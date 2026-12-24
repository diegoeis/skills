# check-03 — writer-setup

Arquivos sob teste: `eis-writer/skills/writer-setup/SKILL.md`, `eis-writer/skills/writer-setup/templates/config.json`, `guardrails.md`, `corrections.md`, `voice-fingerprint.md`, `agents-template.md`, `claude-template.md`.

## SKILL.md — frontmatter

1. Frontmatter tem `name: writer-setup` e `description`. A `description` tem no máximo 1024 caracteres e não contém `<` nem `>`.
2. Só usa campos do spec Agent Skills (`name`, `description`, `allowed-tools`, `license`, `compatibility`, `metadata`). Sem `argument-hint`.

## SKILL.md — comportamento

3. Primeira ação (Step 0) segue as cinco camadas de `data-root.md` (path no pedido, `${user_config.data_root}` com instrução de pular se não substituído, `config.json` na pasta conectada ou diretório de trabalho ou um nível abaixo, `EIS_WRITER_DATA_ROOT` ou path guardado pelo host, pergunta); oferece guardar o path no host quando não há pasta conectada, e nada mais (sem lookup em `~/.claude/` pela skill, sem `${CLAUDE_PLUGIN_DATA}`, sem subir diretórios).
4. Pergunta onde gravar (`DATA_ROOT`) e diz explicitamente que não há default escondido (PRD seção 8).
5. Diz que toda pergunta ou seletor é precedido de contexto, e que no Cowork esse contexto vai pelo user-message tool.
6. Diz explicitamente que **não pergunta nada sobre estilo** e que **não gera descrição de estilo** (PRD princípio 1). O fingerprint é criado como formulário vazio: o `writer-calibrate --fingerprint` preenche, só o juiz de estilo lê.
7. Pede 5 textos por canal, não aceita mais de 5, aceita paths/wikilinks/URLs, e diz que copia verbatim sem editar (PRD seção 5).
8. Canal inicial oferecido é `blog` (PRD seção 8). Diz explicitamente que nada sobre orçamento é perguntado. Não menciona `wordBudget`.
9. Cria `voice/guardrails.md`, `voice/corrections.md` e `voice/voice-fingerprint.md` a partir dos templates; não cria `voice/rules.md`, e diz que nenhum `{{placeholder}}` sobrevive. Não cria `map.md` nem `faq-map.md`, e não cria a pasta `opinions/`.
10. Não extrai nem grava opinião em lugar nenhum: diz que posições e USER são do `eis-personal-map` (`pmap-faq`, `pmap-user`) e aponta `../../references/personal-map.md` (PRD princípio 10).
14. Summary começa com `STATUS:`, aponta o `pmap-faq` como próximo passo pras posições, e define quando é `WARN` (menos de 5 samples).
15. Modos `--channel` e `--samples` exigem `config.json` existente; sem ele, `BLOCKED`. Não existe modo `--opinions`.
16. Diz que idioma nunca é perguntado.
17. References e templates são lidos só no passo que precisa deles, não todos no início.
29. No setup completo (depois dos arquivos de `voice/`), grava `AGENTS.md` e `CLAUDE.md` na raiz do `DATA_ROOT` a partir de `templates/agents-template.md` e `templates/claude-template.md`, e os dois templates estão na lista de references e templates.
30. Nunca sobrescreve um `AGENTS.md` ou `CLAUDE.md` existente. Com workspace achado no Step 0 e um dos dois, ou o `voice-fingerprint.md`, faltando, cria o que falta e diz isso numa linha. Se achar um `voice/rules.md`, avisa numa linha que o plugin não lê mais e não mexe no arquivo.

## templates/config.json

18. Tem `plugin: "eis-writer"`, `judgeModel`, `channels.{{CHANNEL_SLUG}}.samplesPath` e `format`. Sem `wordBudget`, sem contagem de amostras, sem campo de idioma.

## templates/guardrails.md

19. Diz que é camada do prompt, não passe de reescrita ("no second pass" ou equivalente).
20. Diz que os samples e o `corrections.md` têm precedência quando conflitam (ex: dashes). Não menciona `rules.md`.
21. Tem uma seção sobre repetição que cita Zeng & Nini e instrui a **não** variar vocabulário, **não** trocar por sinônimo, reusar palavras como os samples fazem (PRD princípio 6).
22. Não contém instrução do tipo "vary your vocabulary", "avoid repetition" ou "use varied sentence openings" como regra positiva.
23. Cobre os tells estruturais mais fortes do humanizer: not-X-but-Y, one-line closer, run-up opener, argumentar com ninguém, sayings profundos.
24. Não descreve o autor em nenhuma linha.

## templates/voice-fingerprint.md

25. Diz que é o gabarito do juiz de estilo e que nunca entra no prompt de geração; diz que é escrito pelo `writer-calibrate --fingerprint` a partir das amostras e dos textos listados em `sources` (campo do frontmatter, vazio no template), e substituído inteiro a cada run. Não existe mais `templates/rules.md`.
26. Tem as cinco seções vazias (postura e tom; como abre e como fecha; frase e ritmo; palavras do autor; nunca faz), pede uma linha por padrão com um trecho do próprio autor que o mostre, e diz pra manter menor que os samples (PRD seção 4). Não traz nenhum padrão preenchido.

## templates/corrections.md

27. Diz que é append-only, nunca resumido, e cita Cho et al. ou TICL.
28. Define o formato de entrada com trecho rejeitado + explicação.

## templates/agents-template.md

31. É curto (cerca de 200 palavras ou menos) e em inglês.
32. Aponta pras skills (`writer-create` pra escrever, `writer-calibrate` pra registrar correção, `writer-setup` pro `config.json`) e pro `pmap-faq` pras posições.
33. Não descreve o estilo do autor e não repete procedimento de skill (montagem do prompt, formato de correção, limites).
34. Descreve os arquivos do workspace de acordo com `data-root.md` (amostras nunca editadas, `voice-fingerprint.md` é gabarito do juiz e é escrito pelo `writer-calibrate --fingerprint`, samples e correções vencem `guardrails.md`, `corrections.md` só cresce, um arquivo por texto em `drafts/`, sem arquivos de versão).

## templates/claude-template.md

35. Só tem uma linha de título e uma linha mandando ler `@AGENTS.md` (mesma pasta) e segui-lo. Nada mais.
