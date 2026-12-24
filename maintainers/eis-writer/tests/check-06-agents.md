# check-06 — Agentes

Arquivos sob teste: `eis-writer/agents/style-judge.md`, `opinion-judge.md`, `correction-writer.md`. São os três agentes do plugin; não existe outro. Leia também os SKILL.md que os invocam (`writer-create`, `writer-calibrate`) pra verificar que o brief enviado bate com o brief esperado, e `eis-writer/references/personal-map.md`.

## Todos os agentes

1. Cada um tem frontmatter com `name` e `description`; `description` com no máximo 1024 caracteres, sem `<` nem `>`.
2. Nenhum lista `tools`; todos usam `disallowedTools` incluindo `Write`, `Edit`, `Bash`, `Agent` (somente-leitura, sem spawn).
3. Cada um diz que é invocado só pela skill correspondente, nunca proativamente nem por pedido direto do usuário.
4. Cada um define o brief que recebe e responde `STATUS: BLOCKED` quando falta campo ou arquivo.
5. Cada um define o formato exato de saída e diz o que não vem depois dela (sem score, sem sugestão, sem reescrita).
6. Nenhum grava nada; `correction-writer` diz que a skill grava após confirmação do autor.

## style-judge (PRD princípio 8)

7. Pareado: draft vs sample, 3 rodadas, ordem trocada entre rodadas. Cita Cho et al. e os números (55% absoluto, 89% pareado) ou equivalente.
8. Diz que deve rodar em modelo diferente do gerador. Tem `omitClaudeMd: true` no frontmatter (assim como `opinion-judge`), pra não carregar o CLAUDE.md do projeto do usuário.
9. Compara por leitura, sem checklist de traços e sem resumir os samples.
9a. Lê `voice/corrections.md` como evidência sobre o autor ao lado dos samples, sem pontuar o draft item a item; draft que repete padrão rejeitado é menos provável de ser do autor, e a linha de razão da rodada nomeia a correção. Arquivo sem entradas não bloqueia. Marca a leitura como decisão do autor, não resultado dos papers.
10. Instrui a nunca considerar tema, concordância com conteúdo ou "qual é melhor escrito".
9b. Não abre as referências `Fonte:` do fingerprint. Confere o fingerprint depois das três rodadas, e as rodadas não o usam. Lista só onde o draft vai contra um padrão; padrão sem ocasião no texto não é desvio; nunca suaviza, estende ou acrescenta padrão. Arquivo ausente ou sem padrão não bloqueia: `sem fingerprint`. Marcado como decisão do autor.
11. Saída: vitórias de 3, uma linha de razão por rodada, depois o bloco `Fingerprint` (contagem e lista com seção, padrão e citação curta do draft); nada depois, sem nota.
12. O brief esperado (draft path, 2 sample paths, corrections path, fingerprint path, channel) bate com o que `writer-create` Step 4 envia.

## opinion-judge (PRD princípio 9)

13. Compara em três dimensões separadas: posição, raciocínio, referências. Diz que raciocínio diferente pra mesma conclusão é divergência.
14. Diz que as posições registradas são ground truth e não podem ser suavizadas ou reinterpretadas; `pedido` vence a entrada em conflito.
15. Flaga posição firme no draft sem posição registrada como `sem posição registrada`, e contradição com item do USER como divergência própria.
16. Não faz lookup nenhum nem procura posição fora do arquivo recebido; arquivo vazio de posições → `BLOCKED`.
17. Saída: contagem + lista com `arquivo#heading` e citações curtas; sem score; diz que divergência pode significar que o autor mudou de ideia.
18. O brief esperado (draft path, topic, positions path) bate com o que `writer-create` Step 4 envia, inclusive o arquivo `.eval-positions.md` na raiz do `DATA_ROOT`.

## correction-writer (PRD princípio 7)

19. Separa estilo de conteúdo; conteúdo vai pra `Não é estilo` e não vira correção.
20. Cada par tem trecho rejeitado verbatim + explicação em duas partes (o que está inconsistente como padrão; como editar citando a versão do autor).
21. Diz que a versão do autor é a única evidência; nunca declara regra geral que a edição não mostra. Com `instruction`, as palavras do autor são a única evidência: nenhum motivo, regra ou reescrita que o autor não deu; sem trecho aplicável, `Pares: 0`.
22. Agrupa diferenças do mesmo tipo; pula edições triviais que não repetem.
23. Cita Cho et al. sobre explicações carregarem o ganho.
24. Brief esperado (draft path, mais `edited` path ou `instruction` verbatim) bate com o que `writer-calibrate` envia; sem nenhum dos dois, `BLOCKED`.
