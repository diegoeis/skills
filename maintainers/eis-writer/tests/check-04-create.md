# check-04 — writer-create

Arquivo sob teste: `eis-writer/skills/writer-create/SKILL.md`. Leia também `eis-writer/references/prompt-assembly.md`, `eis-writer/references/channel-limits.md`, `eis-writer/references/personal-map.md` e `eis-writer/references/eval-report.md` pra verificar coerência.

## Frontmatter

1. `name: writer-create`; `description` com no máximo 1024 caracteres, sem `<` nem `>`. Só campos do spec Agent Skills.

## Localização do estado

2. Step 0 segue `data-root.md`: `--data-root` ou path em prosa; `${user_config.data_root}` quando substituído; `config.json` na pasta conectada (ou diretório de trabalho) ou um nível abaixo; `EIS_WRITER_DATA_ROOT` ou path guardado pelo host; nada mais. Sem workspace: `BLOCKED`, e a mensagem menciona a opção do plugin como uma das saídas. É o único caso que para a skill.

## Canal (decisão do autor, 2026-10-25)

3. O canal é texto livre no pedido. A skill nunca pergunta o canal e nunca bloqueia por canal não configurado.
4. Manda ler `channel-limits.md` pra resolver limite de caracteres e conjunto de amostras.

## Montagem do prompt

5. Manda ler `prompt-assembly.md` e segue a ordem: guardrails (declarados como cedendo às amostras e às correções), samples, corrections, posições, snippet, instrução de continuar com o limite.
6. Samples: um só conjunto; todas as amostras do conjunto, cota igual do orçamento fixo de 1000; abertura e fechamento. Nunca por tema. Não menciona `wordBudget`.
7. `corrections.md` entra inteiro.
8. Posições: a do pedido e o que `pmap-faq --lookup <tema> --type opinion --user` devolve (manda ler `personal-map.md`). Sem nenhuma — inclusive com o eis-personal-map ausente ou sem resultado —, escreve sem tomar posição e avisa numa linha. Posição do pedido é usada e **não gravada**; aponta `pmap-faq` pra registrar. Nunca lê os arquivos do eis-personal-map direto.

## Geração

9. Diz "uma chamada" ou equivalente, e proíbe regenerar, pedir alternativas e reescrever por gosto.
10. As únicas edições depois da geração são o humanizer limitado, o corte pra caber no limite (frases ou parágrafos inteiros, sem reescrever) e, só com brief, o corte de frase que não vem do brief nem do lookup.
11. Salva em `drafts/<data>-<slug>.md`, sem o canal no nome (o canal fica no frontmatter; nome já usado por outro texto ganha `-2`, `-3`…), e o draft leva o frontmatter da peça final: o `frontmatter` do conjunto em `config.json` quando existe (chaves na ordem, valores fixos copiados, vazios preenchidos só com data ou tema), senão `channel`, `topic`, `created`, `status`. Nada sobre a run no frontmatter (`charLimit`, `chars`, `sampleSet`, `snippetProvided`).

## Autoria e discussão (decisão do autor, 0.3.1)

11a. Texto é sempre autoral: ideias adotadas de fontes viram afirmações em primeira pessoa; nunca estruturado como comentário das fontes (também está na lista de nuncas).
11b. Pedido de "discutir antes de escrever", ou sem tema, não gera: manda seguir o `writer-ideate` (`../writer-ideate/SKILL.md`), que usa `pre-writing-discussion.md` e grava o brief; a geração volta ao Step 2 com o brief quando o autor pede o texto.
11c. Vários textos num pedido: uma geração e um arquivo por texto. Edições pedidas depois da entrega mudam o próprio arquivo do draft, sem criar `-vN`; antes de mudar, a skill copia o arquivo pra `drafts/.before-edit.md` e apaga essa cópia ao fim da rodada (depois do passo de correção, ou quando não há o que gravar). Arquivo novo só quando o autor pede pra manter as duas versões.
11d. Depois de aplicar uma rodada de edição, a skill separa como o texto lê (voz, tom, estilo, estrutura) do que ele diz. No primeiro caso segue o `writer-calibrate` por path relativo (`../writer-calibrate/SKILL.md`) a partir do Step 2, com `drafts/.before-edit.md` como draft e as palavras ou o texto ditado do autor como correção; nada é gravado sem confirmação. No segundo não grava nada e, se for posição, aponta `pmap-faq`. `Edit` está em `allowed-tools`.

## Juízes (só com --eval)

12. Sem `--eval`, nenhum juiz roda. Com ou sem `--eval`, o relatório nunca é gravado.
13. Com `--eval`: spawna `style-judge` e `opinion-judge` passando paths, em `config.judgeModel`; se o host não permitir override, roda e marca `WARN`. O brief do `style-judge` leva o path de `voice/corrections.md` e o de `voice/voice-fingerprint.md`. O brief do `opinion-judge` leva o path do bloco de posições gravado em `.eval-positions.md` na raiz do `DATA_ROOT`, sobrescrito a cada run; sem posição nenhuma, o juiz não roda. Vários textos: um julgado por vez.
14. Diz que o `style-judge` lê `corrections.md` e o fingerprint, que nenhum juiz lê `guardrails.md`, e que o fingerprint nunca é lido pra montar o prompt nem pra editar o draft. O passe do humanizer não cita `rules.md`.

## Pedidos especiais e regras extras (0.14.0)

11e. O Step 1 lista cinco pedidos que não são uma geração comum ou que levam regras extras, cada um com a reference certa (`dictated-blocks.md`, `argument-notes.md`, `short-messages.md`, `explanatory-pieces.md`, `article-diagrams.md`); os dois primeiros seguem no lugar dos Steps 2 a 5.
11f. "Sem citações da fonte" também tira nome de quem falou, da empresa e do produto, números proprietários e a lista de referências, e troca o exemplo da fonte por um hipotético neutro do domínio do autor, sem dado de cliente.
11g. O passe do humanizer lista como tells a corrigir sempre: abertura em revelação, frase que só anuncia a próxima, afirmação de mercado sem base, fecho em negrito decorativo ou de uma linha que repete o parágrafo, mais de duas frases soltas de uma linha, pergunta entre parênteses desajeitada, jargão de outro idioma com equivalente simples; hábito de grafia ou gramática das amostras fica como está e é mencionado.
11h. O corte de rastreio manda recontar as seções depois; seção que ficou fina fica fina e é nomeada no Step 5; nunca preenche com raciocínio que o autor não deu.
11i. O Step 5 tem linhas extras para brief (seções finas, frase que junta duas falas do autor) e para passo que não rodou como descrito (nunca insinuar que uma checagem rodou).
11j. Rodada de edição: relê o arquivo antes de mudar (o autor pode ter editado), e mostra o corpo literal do arquivo quando o autor pede para ler.

## Saída

15. Mostra o texto do draft, depois uma linha com path e contagem de caracteres/limite. Linha extra só quando não houve posição ou quando a posição veio do pedido.
16. Depois, para: não resume, não oferece regenerar, não sugere edição.

## Lista de nuncas

17. A seção final lista: perguntar canal ou bloquear por canal; gerar mais de uma vez; reescrever por gosto; misturar conjuntos ou escolher por tema; resumir samples ou corrections, ou pôr o fingerprint no prompt; inventar posição ou ler os arquivos do eis-personal-map em vez do lookup; estruturar como comentário das fontes; gravar correção de voz sem confirmação ou gravar mudança de conteúdo como correção; gravar o relatório de eval ou ler um anterior; combinar eixos ou decidir pelo autor.

## Coerência com references

18. Nada no SKILL.md contradiz `prompt-assembly.md`, `channel-limits.md`, `personal-map.md` nem `eval-report.md`.
