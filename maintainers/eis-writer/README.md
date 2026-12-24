# eis-writer (manutenção)

Material de quem desenvolve o plugin `eis-writer` (pasta `eis-writer/` na raiz do repositório). Nada aqui é skill nem plugin.

O plugin escreve conteúdo com a voz do autor: tom, estilo, estrutura e opiniões. Toda decisão de design vem de papers listados no PRD; onde não há base empírica, o PRD marca como decisão do autor.

## Onde está cada coisa

| O quê | Onde |
| --- | --- |
| Horizonte: problema, pesquisa, princípios, workspace, skills, agentes, descartado | [`docs/PRD.md`](docs/PRD.md) |
| Contrato de implementação (convenções, regras de design com a fonte, onde vive o estado). Leia antes de editar qualquer skill ou agente | [`rules.md`](rules.md) |
| Invariantes (`tests/invariants.md`), julgados por um agente que não escreveu o plugin | [`tests/`](tests/README.md) |
| Checagens estáticas (frontmatter, YAML estrito, description, estrutura, manifestos, agentes, templates, paths citados, placeholders, estado, paths de máquina, versões) | [`scripts/validate.sh`](scripts/validate.sh) |

## O que o plugin faz

- `writer-setup`: cria o workspace (a pasta que o autor escolhe) e copia verbatim 5 textos por canal. Não extrai opinião nem descreve estilo.
- `writer-ideate`: pesquisa e escolha do tema a partir de `ideation/sources.md`; discute antes de escrever e grava um brief. Nunca escreve a peça.
- `writer-create`: monta um prompt (guardrails → amostras → correções → posições → snippet), gera uma vez, corta para o limite e mostra o texto. Juízes só com `--eval`. O Step 1 aponta as references de pedidos especiais.
- `writer-calibrate`: grava pares de correção de voz (sempre com confirmação) em `corrections.md`; o modo `--fingerprint` escreve o `voice-fingerprint.md`, gabarito do juiz de estilo.
- As posições vêm do plugin `eis-personal-map`, por `pmap-faq --lookup`. Leitura apenas.

## O que o plugin nunca faz

Gerar descrição de estilo para a geração, reescrever em passes, inventar posição, ler ou escrever os arquivos do `eis-personal-map`, dar nota absoluta ou veredito composto, revisar o draft sozinho depois do eval, guardar regra de um autor específico (isso é do workspace dele).

## Fluxo de uma alteração

1. Ler `rules.md` e o trecho do PRD que a regra toca.
2. Editar; skill e reference em inglês, sem nome de autor nem path de máquina.
3. `bash maintainers/eis-writer/scripts/validate.sh` a partir da raiz do repositório (precisa passar).
4. Rodar o juiz de invariantes quando a alteração toca uma delas (`tests/README.md` tem o prompt) e registrar a rodada no histórico de lá.
5. Bump de versão em `eis-writer/plugin.json` e `eis-writer/.claude-plugin/plugin.json` (sempre iguais).
6. `maintainers/scripts/check-sensitive.sh` antes de qualquer push.
