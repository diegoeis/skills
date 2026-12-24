# Testes de conformidade

Cada arquivo `check-NN-*.md` descreve o que precisa ser verdade em um bloco do plugin, contra o `PRD.md` e o `maintainers/eis-writer/rules.md`. Os checks são executados por um agente **que não participou da escrita** do bloco: o juiz lê o PRD, as regras e os arquivos sob teste, e responde PASS ou FAIL por item, com evidência (path e linha ou trecho).

## Como rodar

Abra um agente novo (sub-agente `general-purpose` ou sessão separada) com este prompt, trocando `NN`:

```
Você é um juiz de conformidade. Não escreveu nenhum arquivo deste repositório.
Leia, nesta ordem:
1. maintainers/eis-writer/docs/PRD.md
2. maintainers/eis-writer/rules.md
3. maintainers/eis-writer/tests/check-NN-*.md
4. Os arquivos que o check manda ler.

Para cada item do check, responda PASS ou FAIL. Em FAIL, cite o path e o trecho
que viola, e o trecho do PRD ou das regras que exige o contrário. Em PASS, cite
o path e a linha que satisfaz. Não sugira correções; só julgue.
Termine com um bloco `RESULTADO: N PASS / M FAIL`.
```

Rode o check do bloco sempre que um arquivo dele mudar. Rode todos antes de entregar uma versão, depois do `maintainers/eis-writer/scripts/validate.sh` (que cobre o que é verificável por script: frontmatter, tamanho da description, placeholders, lugar do estado).

## Histórico de execuções

| Data | Check | Resultado | Correções |
| --- | --- | --- | --- |
| 2026-09-19 | check-01 | 10/10 | — |
| 2026-09-19 | check-02 | 21/22 → 22/22 | data-root.md: "idioma nunca é perguntado" estava só implícito |
| 2026-09-19 | check-03 | 31/31 | — |
| 2026-09-19 | check-04 | 18/20 → 20/20 | description com 1061 chars; opinion-judge recebia texto colado em vez de path |
| 2026-09-19 | check-05 | 18/18 | — |
| 2026-09-19 | check-06 | 28/31 → 31/31 | opinion-extractor sem "never on direct user request"; saída sem "no suggestion/no rewrite"; brief bulk do setup sem o path do map.md |
| 2026-09-20 | teste real → regra de amostras | 16/16 | Primeiro `/writer-setup` real: com `wordBudget` configurável e amostras inteiras, 2 posts longos consumiram o orçamento e 3 ficaram de fora. Reescrito: 1000 fixo, ⌊1000/N⌋ por amostra, parágrafos inteiros abertura→fechamento, sem config. Extração de opiniões passou a ser uma amostra por vez, leitura integral, até 10 candidatos, lotes de 5 pra confirmar; novo modo `--opinions`. Itens re-julgados: check-02 #4,9,10; check-03 #7,8,10,13,14,15,18; check-04 #5; check-06 #19,25,26; coerência entre PRD/rules/references/skills |
| 2026-09-20 | auditoria doc oficial | 7/7 | Após verificar Plugins reference, Skills, Subagents, Agent Skills spec e Cowork architecture: adicionado `userConfig.data_root` (camada 2 de descoberta), `omitClaudeMd` nos juízes, justificativa do `CLAUDE_PLUGIN_DATA` reescrita com fonte. Itens re-julgados: check-01 #2, check-02 #1-2, check-03 #3, check-04 #2, check-06 #8, coerência PRD/rules/data-root |
| 2026-10-05 | check-07 (novo), 06, 03, 05 — writer-faq | 28/28, 31/32 → 32/32, 31/31, 19/19 | Nova skill `writer-faq` + agente `faq-extractor` + reference/template `faq-map.md`. Falha pré-existente: `writer-setup` Round 4 não enviava `mode: sample` ao `opinion-extractor`; corrigido. check-05 reordenado (item 19 depois do 18) |
| 2026-10-25 | check-04 (reescrito), 02, 03, 06 — writer-create simplificado | 18/18, 25/26 → 26/26, 31/31, 32/32 | Canal vira texto livre (`channel-limits.md`: limite de caracteres + conjunto de amostras por `format`), sem BLOCKED por canal ou por opinião (posição do pedido + mapa), juízes só com `--eval`, `opinion-judge` aceita `request_position`. Falha pré-existente: `data-root.md` não dizia "sem default escondido"; corrigido |
| 2026-12-09 | 02 (novo bloco personal-map), 03, 04, 05 (reescrito), 06 — posições saem do plugin | 32/32, 25/25, 21/21, 14/14, 24/24 | `writer-faq`, `faq-map.md`, `faq-extractor`, `opinion-extractor` e o modo `--opinion` do calibrate saíram; posições e SOUL passam a vir do `eis-personal-map` por `pmap-faq --lookup`; `opinion-judge` recebe o bloco de posições por arquivo. check-07 removido junto com a skill. Falha pré-existente: `pre-writing-discussion.md` não dizia voltar ao Step 2; corrigido (check-04 20/21 → 21/21) |

## Regras dos checks

- Um check testa conformidade com o PRD e as regras, não qualidade de prosa.
- Cada item é verificável lendo arquivos. Nada de "parece bom".
- Um item que depende de comportamento em runtime (ex: "a skill para quando não há opinião") é testado pela presença da instrução explícita no SKILL.md, não pela execução.
- Checks são adicionados junto com o bloco, nunca depois.

## Lista

| Check | Bloco | Arquivos sob teste |
| --- | --- | --- |
| `check-01-scaffold.md` | Estrutura | `eis-writer/plugin.json`, `eis-writer/.claude-plugin/plugin.json`, `eis-writer/README.md`, `maintainers/eis-writer/` |
| `check-02-references.md` | References | `eis-writer/references/data-root.md`, `prompt-assembly.md`, `eval-report.md`, `channel-limits.md`, `personal-map.md`, `pre-writing-discussion.md`, `ideation-sources.md` |
| `check-03-setup.md` | writer-setup | `eis-writer/skills/writer-setup/SKILL.md` e `templates/` |
| `check-04-create.md` | writer-create | `eis-writer/skills/writer-create/SKILL.md` |
| `check-05-calibrate.md` | writer-calibrate | `eis-writer/skills/writer-calibrate/SKILL.md` |
| `check-06-agents.md` | Agentes | `eis-writer/agents/*.md` |
| `check-07-fingerprint.md` | writer-calibrate --fingerprint | `eis-writer/skills/writer-calibrate/references/fingerprint.md` e o modo no SKILL.md |
| `check-08-ideate.md` | writer-ideate | `eis-writer/skills/writer-ideate/`, `eis-writer/references/ideation-sources.md`, `writer-setup/templates/sources.md` e os trechos de ideação/brief nas outras skills |
| `check-09-shareable.md` | Plugin compartilhável | `eis-writer/` inteiro; as references de pedidos especiais (`dictated-blocks.md`, `argument-notes.md`, `short-messages.md`, `explanatory-pieces.md`, `article-diagrams.md`) |
| 2026-12-13 | 02, 03, 04, 05, 06 — sai `evals/`, juiz lê correções, correção na conversa | 31/31, 25/25, 22/22, 15/15, 25/25 | `evals/baseline/` e `evals/history/` saíram: o relatório do `--eval` é só mostrado; o bloco de posições vai pra `.eval-positions.md`. `style-judge` recebe `corrections.md` (decisão do autor, sem paper). `writer-create` segue o `writer-calibrate` quando o autor corrige voz, tom, estilo ou estrutura de um draft entregue; `correction-writer` aceita `instruction` (palavras do autor). Tensões apontadas pelos juízes e corrigidas depois da rodada: versão anterior "intacta" × `status: calibrated`; arquivo temporário em `drafts/` × nunca escrever fora de `voice/` |
| 2026-12-13 | 02, 03, 04, 06 — fingerprint do autor como gabarito do juiz; sai `voice/rules.md`; `AGENTS.md`/`CLAUDE.md` no workspace | 30/30, 32/32, 19/19, 24/24 | `voice/voice-rules/voice-fingerprint.md` (formulário vazio no setup, só o autor escreve, só o `style-judge` lê, fora da geração); linha `Fingerprint` no relatório; prompt sem bloco de rules ([1]..[6]); setup cria `AGENTS.md` e `CLAUDE.md` na raiz sem sobrescrever. Apontado pelos juízes e corrigido depois da rodada: `channel-limits.md` citava o bloco [7]; `data-root.md` ainda dizia "rules"; a proibição de usar o fingerprint na geração só estava no Step 4 do `writer-create`; `0 desvios` do juiz × `sem desvios` do relatório |
| 2026-12-13 | 07 (novo), 01, 03 — `writer-voice --fingerprint` | 14/14, 10/10, 32/32 | Nova skill `writer-voice` com o modo `--fingerprint` (instruções em `references/fingerprint.md`, dentro da skill): escreve o `voice-fingerprint.md` a partir das amostras, sem perguntar. Saiu a regra "só o autor escreve o fingerprint". Apontado pelo juiz e corrigido depois da rodada: resíduos de "declarado pelo autor" em rules e PRD; desempate com mais de cinco padrões; rótulo de padrão que vale em parte dos conjuntos; `Never does` sem candidato; "palavras que nunca usaria" saiu da seção de palavras (ausência é só de `Never does`) |
| 2026-12-13 | 07 — fontes extras no `--fingerprint` | 16/16 | O modo lê as amostras e também arquivos, pastas e URLs que o autor passar; a lista fica em `sources` no frontmatter e é relida nas próximas runs; fonte extra nunca vira amostra. Apontado pelo juiz e corrigido depois da rodada: quatro trechos (rules, PRD, setup) ainda diziam "a partir das amostras"; `sources` não guardava o conjunto de cada fonte |
| 2026-12-13 | 01, 02, 04, 05, 07 — fingerprint vira modo do `writer-calibrate`; arquivo em `voice/`; draft sem canal no nome | 9/10, 25/25, 20/21, 16/16, 15/17 → 17/17 | A skill `writer-voice` saiu: `writer-calibrate --fingerprint` cria ou atualiza `voice/voice-fingerprint.md` (regras em `writer-calibrate/references/fingerprint.md`); `writer-create` salva em `drafts/<data>-<slug>.md`. check-07 #4 e #5 cobravam do `SKILL.md` regras que ficam no reference: viraram 13a e 13b, sem re-julgar. Falhas pré-existentes, não corrigidas: check-01 #2 (`displayName` no manifesto) e check-04 #18 (passe do humanizer no `writer-create` contra PRD §3.5/3.6) |
| 2026-12-13 | 04, 05 — draft com o frontmatter da peça final | 19/20 → 20/20, 16/16 | O draft leva o `frontmatter` do conjunto em `config.json` (sem ele: `channel`, `topic`, `created`, `status`); saíram `type: writer-draft`, `charLimit`, `chars`, `sampleSet`, `snippetProvided`; o `writer-calibrate` não altera mais o draft (`status: calibrated` saiu). Falha: `pre-writing-discussion.md` ainda mandava atualizar `chars`; corrigido depois da rodada, sem re-julgar |
| 2026-12-13 | sem rodada de juízes — edição no próprio draft | só `validate.sh` | Rodadas de edição mudam o arquivo do draft, sem `-vN`; o texto de antes da rodada fica em `.draft-before-edit.md` (raiz do `DATA_ROOT`, sobrescrito), usado pelo `writer-calibrate`. Checks 02, 03, 04 e 05 atualizados, não julgados |
| 2026-12-19 | 08 (novo), 04, 03, 02 — `writer-ideate` (0.13.0) | 21/21, 20/22 → corrigido, 31/32 → corrigido, 33/34 → corrigido | Nova skill `writer-ideate`: fontes em `ideation/sources.md` (`type`, `where`, `read`, `use`), fonte avulsa no pedido, 3 a 5 opções, brief em `ideation/briefs/`; `writer-create --brief`; a discussão antes de escrever fecha no brief. Corrigido depois da rodada: corte de rastreio com brief listado como terceira edição; check-04 #10 e #11b atualizados ao novo fluxo; `agents-template.md` de volta a menos de 200 palavras; PRD §4 e §5 com `ideation/` e o ideate; `prompt-assembly.md` diz onde entra o brief; `use` ausente vira `on-request`; caps do ideate marcados como decisão do autor |
| 2026-12-24 | 01, 02, 04, 05, 08, 09 (novo) — regras de voz saem de uma skill local do autor (`author-voice-drafting`) | só `validate.sh`; checks atualizados, não julgados | O que servia a qualquer autor entrou no plugin (0.14.0): cinco references novas (`dictated-blocks`, `argument-notes`, `short-messages`, `explanatory-pieces`, `article-diagrams`), mais itens em `writer-create`, `writer-ideate`, `writer-calibrate`, `pre-writing-discussion`, `prompt-assembly` e `ideation-sources`; o que era do autor foi para o workspace dele. Material de manutenção trazido para `maintainers/eis-writer/` e adaptado ao layout do repositório de skills (sem `pack.sh`). Falhas anteriores ainda abertas: check-01 #2 (`displayName` no manifesto) e check-04 #18 (passe do humanizer no `writer-create` contra PRD §3.5/3.6) |
