# check-07 — writer-calibrate --fingerprint

Arquivos sob teste: `eis-writer/skills/writer-calibrate/SKILL.md` (só a parte do modo) e `eis-writer/skills/writer-calibrate/references/fingerprint.md`. Leia também `eis-writer/skills/writer-setup/templates/voice-fingerprint.md`, `eis-writer/references/eval-report.md` e `eis-writer/agents/style-judge.md` pra verificar coerência.

## SKILL.md

1. A `description` do `writer-calibrate` tem no máximo 1024 caracteres, sem `<` nem `>`, e cita a flag `--fingerprint`, o arquivo `voice/voice-fingerprint.md` e arquivos ou URLs extras. Não existe skill `writer-voice`.
2. O modo acha o workspace pelo Step 0 e é silencioso: sem workspace, `STATUS: BLOCKED`, sem perguntar. Não precisa de draft nem de confirmação.
3. A skill só aponta o modo (as regras, inclusive os nuncas do modo, ficam no reference; itens 13a e 13b): manda ler `references/fingerprint.md` (dentro da pasta da skill) e segui-lo no lugar dos Steps 1 a 5, sem repetir as regras dele. Cria o arquivo se não existe e atualiza se existe. Pedido sem flag que pede o fingerprint roda esse modo.

## references/fingerprint.md

6. As fontes são as amostras de `voice/samples/`, todas, lidas inteiras em toda run, mais as fontes extras; não lê drafts nem correções.
6a. Fontes extras (arquivos, pastas, wikilinks, URLs) vêm do pedido, são lidas inteiras, nunca viram amostra nem são copiadas pra `voice/samples/`. Contam no conjunto que o autor indicar; sem indicação, formam o conjunto `extra`. Fonte ilegível, ou que não é texto do próprio autor, fica de fora e é nomeada no summary; nada é preenchido de memória.
6b. As fontes usadas ficam em `sources` no frontmatter, cada uma com `source` e `set`; run sem fonte no pedido relê as listadas; pedido com fontes soma à lista; o autor tira uma dizendo isso.
7. Padrão só conta se aparece em mais da metade dos textos de um conjunto, e leva um trecho copiado literalmente de um dos textos. Padrão de um conjunto só leva o nome do conjunto.
8. `Never does` vem só dos tells de `guardrails.md` que nenhum texto faz; sem trecho.
8a. Cada trecho leva embaixo uma linha `Fonte:` com o texto de onde foi copiado (path relativo ao workspace pra amostra; path ou URL como veio pra fonte extra); é registro, ninguém precisa abrir.
9. Define o que é padrão (algo verificável num texto novo; não qualidade, não tema), uma linha no imperativo, no idioma das amostras.
10. Mantém frontmatter, intro e as cinco seções do template, na ordem; até cinco padrões por seção; seção sem padrão fica com o heading e uma linha dizendo isso; atualiza `updated`.
11. O arquivo é substituído inteiro a cada run e fica menor que as 1000 palavras de amostra da geração.
12. Marca a escrita automática como decisão do autor, não resultado dos papers, e diz por que o risco é aceito (fora da geração; trecho literal por padrão).
13. Summary com `STATUS: OK | WARN`, path, contagem de padrões, de amostras e de fontes extras; `WARN` com conjunto de menos de três textos, seção sem padrão ou fonte deixada de fora; nenhum comentário sobre o estilo.

13a. Diz que o fingerprint nunca entra no prompt de geração nem num draft.
13b. Lista o que o modo nunca faz: perguntar ao autor, editar amostra, escrever outro arquivo que não `voice/voice-fingerprint.md`.

## Coerência

14. As seções e o formato que o modo escreve batem com o que o `style-judge` espera ler (headings, linha de padrão, `Never does`) e com o template.
