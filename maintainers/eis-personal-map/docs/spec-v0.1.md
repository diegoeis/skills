# eis-personal-map — spec v0.1 (decisões do dono, 2026-12-09)

Fonte única das decisões para todas as threads deste trabalho. Mudou algo? Muda aqui.

## O plugin

- Nome: `eis-personal-map`. Repo: `eis-personal-map/` (repo skills, pasta de manutenção `maintainers/eis-personal-map/`).
- Guarda o mapa pessoal do dono: `USER.md` (quem sou, princípios, crenças, como raciocino, o que rejeito) e as FAQs (perguntas e respostas, incluindo opiniões).
- Pasta de trabalho: `<eis-ops>/personal-map/` (regra do eis-ops: subpasta com o nome do plugin sem `eis-`). O setup acha o eis-ops pelo pointer; sem eis-ops, pergunta onde criar (como os outros plugins).
- Conteúdo:
  - `personal-map/USER.md`
  - `personal-map/faqs/FAQ - <about>.md` (uma por `about`)
  - `personal-map/config.json`, `faqs.json`, `questions.json` (índices derivados dos arquivos)
- Skills (prefixo `pmap-`):
  - `pmap-setup`: cria/mostra/edita a pasta e a config; registra no eis-ops (`eis_ops.py register`).
  - `pmap-user`: cria e edita o `USER.md`. Método vem do `deprecated/eis-opinion-map` (opinion-setup + `user-judge`, regras de fidelidade). Cada item declarado aponta a origem: `declarado YYYY-MM-DD · [[Nota#^block-id]]` ou `declarado em conversa YYYY-MM-DD`. O formato deve aceitar o USER.md atual sem mudança (seções: Quem sou, Princípios, Crenças, Como raciocino, O que rejeito).
  - `pmap-faq`: base = `eis-ontology-graph/skills/graph-faq` + `references/faq.md`. Mantém: add/edit/delete pergunta, editar about/descrição/related/propriedades/categoria, apagar FAQ, `--from <url ou nota>` (até 7 perguntas), `--review-duplicates` + "aplica", tipos `how-to`/`explainer`/`opinion`, `Type:` e `Source:` obrigatórios, ASD-STE100, confirmação antes de gravar.
  - `pmap-faq --lookup <pergunta ou termos>` (contrato fixo; o eis-writer depende deste nome): busca somente leitura, sem perguntas, para **qualquer um** (o dono no chat, o eis-writer, outros agentes). Retorna as entradas que casam por significado (pergunta, resposta, tipo, fontes, about, arquivo#heading) e, quando pedido, os trechos do USER.md que se aplicam. Filtros opcionais: `--type`, `--about`. Nada encontrado = diz que não há, nunca inventa.

## Diferenças em relação ao graph-faq

- `about` é livre: aponta para qualquer nota ou nome do usuário (`"[[<nota ou nome>]]"`), sem depender do `entities.json` nem do ontology-graph. Os links formam o grafo no Obsidian. `related` também aceita qualquer link.
- Sem dependência do ontology-graph em nada (categorias ficam na própria config do personal-map).

## O que NÃO entra (decisão)

- Do eis-writer: nada de `Status`, `Review-by`, `Superseded-by`, `Keywords`, `Scope`.
- Extração em massa (scan de vários arquivos / massa de dados): fica para uma skill futura do personal-map. Não entra na v0.1.
- Página web: depois. v0.1 = só skills (+ evals).

## Desacoplamento dos outros plugins

- `eis-ontology-graph`: sai tudo de FAQ (skill `graph-faq`, `references/faq.md`, `faqsFolder`, `faqs.json`, `questions.json`, view de FAQ da página e testes). Volta a ser só entidades. Os arquivos de FAQ no vault NÃO são apagados (a migração move depois).
- `eis-answer-assistant` e qualquer outro: remover instruções que leem ou redirecionam para FAQ. Ficam independentes, sem `--lookup` por enquanto.
- `eis-writer`: único consumidor. Saem `writer-faq`, `references/faq-map.md`, `agents/faq-extractor.md`, `opinions/map.md` como fonte, e o modo `--opinion` do `writer-calibrate` (e o `opinion-extractor` do setup, se só servia ao map.md). `writer-create` e `opinion-judge` passam a obter posições e USER via `--lookup` do eis-personal-map; sem o plugin instalado, o texto não toma posição (como hoje sem entrada no map).

## Migração (depois do plugin pronto)

- `USER.md`: restaurar do backup um backup do mapa de opiniões anterior.
- 6 FAQs de `eis-ops/ontology-graph/faqs/` → `personal-map/faqs/`.
- `writer-workspace/opinions/map.md` (180 linhas) → perguntas `opinion`, gravadas direto, sem revisão do dono.
- `writer-workspace/opinions/faq-map.md` (48 fatos) → perguntas `explainer`/`how-to`; depois revisão de duplicadas.
