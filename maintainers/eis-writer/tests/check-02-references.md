# check-02 — References

Arquivos sob teste: `eis-writer/references/data-root.md`, `eis-writer/references/prompt-assembly.md`, `eis-writer/references/eval-report.md`, `eis-writer/references/channel-limits.md`, `eis-writer/references/personal-map.md`.

## data-root.md

1. Descreve exatamente cinco camadas pra encontrar `DATA_ROOT`, nesta ordem: path no pedido; `${user_config.data_root}` quando o host substitui (com a instrução de pular se a string literal aparecer); `config.json` na pasta conectada (ou diretório de trabalho) ou um nível abaixo; `EIS_WRITER_DATA_ROOT` ou path guardado pelo host; pergunta só em modo interativo ou setup. Nenhuma outra (sem lookup em `~/.claude/` pela skill, sem `${CLAUDE_PLUGIN_DATA}` como estado, sem subir diretórios).
2. Diz que não há default escondido e que o setup pergunta onde gravar (PRD seção 8). Justifica por que não usa `${CLAUDE_PLUGIN_DATA}` citando a doc oficial (Plugins reference) e a arquitetura do Cowork (Help Center), com link.
3. O layout de pastas bate com o PRD seção 4: `config.json`, `voice/samples/<canal>/`, `voice/guardrails.md`, `voice/corrections.md`, `voice/voice-fingerprint.md` (lido só pelo juiz de estilo), `drafts/` (com `.before-edit.md` só durante uma rodada de edição), `.eval-positions.md`, `AGENTS.md` e `CLAUDE.md` na raiz; **não** tem pasta `evals/`. **Não** tem `opinions/`, `map.md` nem `faq-map.md`, e diz que as posições do autor vivem no `eis-personal-map`.
3a. `channels.<slug>.frontmatter` é opcional: o frontmatter da peça final do conjunto (chaves na ordem, valores fixos, vazios pros que mudam); o setup não pergunta; sem ele o draft leva `channel`, `topic`, `created`, `status`.
4. O schema de `config.json` tem `plugin: "eis-writer"`, `judgeModel`, `channels.<slug>.samplesPath`. **Não** tem `wordBudget` nem contagem de amostras; diz que ambos são constantes (5 amostras, 1000 palavras). Diz que `judgeModel` deve diferir do gerador e cita Cho et al.
5. Não tem campo de idioma e diz que idioma nunca é perguntado.
6. Define o frontmatter mínimo dos arquivos de sample e diz que o corpo é verbatim, nunca editado.

## prompt-assembly.md

7. A ordem do prompt é exatamente: guardrails, samples, corrections, posições, snippet, instrução de continuar (PRD seção 4). Não existe bloco de rules.
8. Diz que os guardrails cedem ao que as amostras fazem e às correções, e que isso deve ser dito explicitamente no prompt.
9. Samples: de um só conjunto, escolhido pelo canal nomeado conforme `channel-limits.md`; nunca por similaridade de tema; **todas** as amostras entram, cada uma com cota igual de um orçamento fixo de 1000 palavras (⌊1000/N⌋); dentro da cota, parágrafos inteiros, abertura primeiro e fechamento depois; parágrafo que estoura a cota é pulado; amostra curta entra inteira; sobra não é redistribuída. Cita Wang et al. Não menciona `wordBudget` como valor de config.
10. Diz que samples são apresentados como trechos de abertura e fechamento, não resumidos nem descritos.
11. `corrections.md` entra inteiro, nunca resumido. Cita Cho et al.
12. Posições vêm do pedido e do `pmap-faq --lookup` (entradas + itens do USER), com ponteiro pra `personal-map.md`; o pedido vence em conflito. Sem nenhuma das duas — inclusive com o eis-personal-map ausente —, a geração continua com a instrução explícita de não tomar posição. Nunca inventa posição.
13. Snippet: opcional, cita Wang et al.
14. Diz que a geração é por continuação, uma vez só, e que reescrita em passes é proibida. Cita Jemama e Zeng & Nini.
15. Lista o que nunca entra no prompt, incluindo descrição de estilo, o `voice-fingerprint.md` do autor e samples de mais de um conjunto.
16. Menciona que blocos fixos vêm primeiro pra aproveitar prompt caching.

## eval-report.md

16b. Diz que o relatório só existe com `--eval`, é mostrado na conversa e não é gravado.
17. Três eixos, cada um numa linha, sem score composto e sem veredito pass/fail.
18. Eixo 1 (`Estilo (script)`) marcado como `pendente` até o `style-scorer` existir.
19. Eixo 2 (`Estilo (juiz)`): pareado, 3 rodadas com ordem trocada, reporta vitórias; juiz em modelo diferente do gerador; cita Cho et al. O juiz recebe também `voice/corrections.md`, e o texto marca isso como decisão do autor, não resultado dos papers.
19a. Linha `Fingerprint`, segunda linha do eixo 2: o juiz recebe `voice/voice-fingerprint.md` e lista os desvios, sem nota; padrão que o texto não teve ocasião de mostrar não é desvio; as rodadas não usam o fingerprint; `sem fingerprint` quando o arquivo falta ou está vazio; marcado como decisão do autor; desvio dá `WARN`.
20. Eixo 3 (`Opinião`): lista de divergências, sem nota. O bloco de posições vai pra `.eval-positions.md` na raiz do `DATA_ROOT`, sobrescrito a cada run.
21. Diz explicitamente que o relatório não manda revisar e não dispara revisão automática.
22. Diz que não há persistência: o relatório não é gravado e nenhuma skill lê relatório anterior; aponta `writer-calibrate` (voz) e `pmap-faq` (posição).

## personal-map.md

25a. Define a chamada fixa `pmap-faq --lookup <pergunta ou termos> [--type opinion|explainer|how-to] [--about X] [--user]`, somente leitura, que não pergunta nada e nunca inventa entrada.
25b. Diz o que volta por entrada (pergunta, resposta, tipo, fontes, `about`, `arquivo#heading`) e que o `--user` traz os itens do USER que se aplicam.
25c. Diz que `writer-create` e a discussão prévia usam sempre `--type opinion`, e que fato (`explainer`, `how-to`) não entra no bloco de posições.
25d. Trata como o mesmo caso: plugin não instalado, skill indisponível e lookup sem resultado. Nos três, o texto não toma posição, a run avisa numa linha e aponta o `pmap-faq`; nunca bloqueia, nunca inventa, nunca lê os arquivos do eis-personal-map direto.
25e. Define a ordem do bloco de posições (pedido, entradas, itens do USER) e quem vence em conflito (pedido sobre entrada; entrada contra USER = não toma lado).
25f. Diz que o `opinion-judge` não faz lookup; recebe o bloco por arquivo.

## pre-writing-discussion.md e ideation-sources.md

26. `pre-writing-discussion.md`: o passo 1 manda ler a passagem da tese com o contexto e perguntar sobre a segunda afirmação embutida; o passo 2 traz as três origens de posição (lookup, drafts do autor, notas do autor fora do mapa) e pede para apontar contradição entre afirmação nova e draft ou entrada; fonte nunca vem de identificador lembrado; número só visto em snippet é pista; cada rodada fecha com o que está fechado, o outline marcado com a fala do autor e as lacunas.
27. A seção de ditado e as Revision rounds dizem: ditado com erro de transcrição é reformulado em lista numerada; resposta a outra pergunta é reformulada com exemplos; "não fala da empresa" é total; adição ditada que contradiz o resto vira pergunta numerada; "o que eu defendo é..." dá a posição e não o texto final; mudança que o autor não pediu mas a rodada forçou é listada à parte; rodada que muda o conteúdo não grava correção de voz e compara com o mapa.
28. `prompt-assembly.md` [4]: entrada do mapa é insumo de raciocínio e nunca texto a colar; com brief, o `Author's position` é a posição inteira e o lookup só confirma e aponta divergência.
29. `ideation-sources.md` diz que a skill só edita `sources.md` quando o autor pede no pedido para adicionar fonte, e dá a regra para acervo sem data nem engajamento e para pasta volátil.

## channel-limits.md

23. Limite em caracteres com espaços por canal; limite dito no pedido vence a tabela; canal fora da tabela fica sem limite.
24. Ajuste ao limite só corta frases ou parágrafos inteiros, sem reescrever.
25. Escolha do conjunto: mesmo nome → mesmo `format` → o que existir. Nunca mistura conjuntos nem escolhe por tema.