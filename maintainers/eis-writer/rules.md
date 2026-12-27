# Regras do projeto

Regras para quem desenvolve o plugin `eis-writer`. O plano em `maintainers/eis-writer/docs/PRD.md` é o horizonte; estas regras são o contrato de implementação. Visão geral e como rodar as checagens: `maintainers/eis-writer/README.md`. Toda regra de design tem um paper por trás (listados no plano); regra sem paper está marcada como decisão do autor.

## Layout do repositório

- `eis-writer/` (raiz do repositório) é o plugin. Só o que está aqui é distribuído. Nunca colocar docs de manutenção, planos ou arquivos locais dentro dela.
- `maintainers/eis-writer/` guarda o plano (`docs/PRD.md`), estas regras (`rules.md`), as invariantes (`tests/invariants.md`) e o `scripts/validate.sh`. Não há empacotamento: o plugin é instalado direto da pasta.

## Convenções do plugin

- Skills em `eis-writer/skills/<nome>/SKILL.md`; sub-agentes em `eis-writer/agents/<nome>.md`; templates dentro da skill que os usa, em `eis-writer/skills/<nome>/templates/`; instruções de um modo que só uma skill usa em `eis-writer/skills/<nome>/references/` (ex.: `writer-calibrate/references/fingerprint.md`); conhecimento compartilhado em `eis-writer/references/` (contratos: `data-root`, `prompt-assembly`, `channel-limits`, `personal-map`, `eval-report`, `ideation-sources`, `pre-writing-discussion`; métodos de pedidos que não são uma geração comum ou que levam regras extras: `dictated-blocks`, `argument-notes`, `short-messages`, `explanatory-pieces`, `article-diagrams`, apontados pelo Step 1 do `writer-create`), referenciado por path relativo à pasta da skill (`../../references/...`; templates da própria skill em `templates/`). Nada de `${CLAUDE_PLUGIN_ROOT}` em `eis-writer/`: o plugin roda em qualquer host (Claude Code, Cowork, Hermes) e o `validate.sh` recusa a variável. Cada skill que chama sub-agente diz que, em host que não registra agents de plugin, roda um sub-agente com o arquivo de `../../agents/` como instruções e passa paths absolutos no brief. Primeira ação de toda skill é localizar o estado; references e templates são lidos só no passo que precisa deles.
- Frontmatter de SKILL.md usa só os campos do spec Agent Skills (`name`, `description`, `allowed-tools`, `license`, `compatibility`, `metadata`). Flags vão na `description`. A `description` tem no máximo 1024 caracteres, não pode conter `<...>` e o frontmatter inteiro precisa carregar num parser YAML estrito (valor com `: ` vai entre aspas). O `maintainers/eis-writer/scripts/validate.sh` checa os três.
- Prefixo das skills: `writer-`. Nomes em kebab-case, em inglês.
- Conteúdo das skills e agentes em inglês. O idioma de saída segue o idioma em que o usuário escreve; nunca se pergunta.
- Seguir a documentação oficial de plugins: https://docs.claude.com/en/docs/claude-code/plugins-reference.
- Modo silencioso por padrão, com `STATUS: OK | WARN | BLOCKED` na primeira linha. Perguntas só com `--interactive`. Exceção: `writer-create` nunca pergunta e mostra o texto direto; `STATUS` só aparece em `BLOCKED` (sem workspace) e no relatório do `--eval`. Exceções: `writer-setup`, `writer-calibrate` e `writer-ideate`, interativos por natureza (o autor decide antes de gravar; o ideate espera a escolha e faz a discussão, sem linha `STATUS`).
- Nunca inventar dados, posições ou referências. Sem posição no pedido nem no eis-personal-map, `writer-create` escreve sem tomar posição (decisão do autor: o BLOCKED deixava o fluxo burocrático).
- Não expor nomes de clientes ou dados sensíveis em artefatos gerados.
- **Nada de um autor específico dentro do plugin.** Ele é compartilhável: sem nome de autor (a atribuição no manifesto é a exceção), sem paths pessoais ou de máquina, sem nome de host ou de ferramenta de um ambiente particular, sem token, sem suposição de idioma além do que o plugin já tem. Regra de voz, estilo ou estrutura de um autor mora no workspace dele (`voice/guardrails.md` para o que é proibido, `voice/corrections.md` só para pares TICL, `config.json` para o que é do canal). O `AGENTS.md` do workspace aponta para esses arquivos e guarda, em `## User rules`, as regras específicas que o usuário disser; as skills e qualquer agente podem gravar ali. Estilo, tom e estrutura não entram, nem regra que contradiga esses arquivos (decisão do autor, 2026-12-27; `data-root.md`). O que serve a qualquer autor entra no plugin, em um lugar só: o método do fluxo na skill; o que é lido por mais de uma skill em `eis-writer/references/`. Regra guardada em dois lugares é bug.
- Skills e agentes descrevem o que precisa ser verdade no resultado e o mínimo de procedimento. Não prescrever queries literais ou caps arbitrários fora dos que vêm dos papers, de teste real ou de decisão do autor marcada como tal (orçamento de palavras, número de rodadas do juiz, teto de candidatos por amostra; no ideate, 3 a 5 opções e 10 itens por fonte sem `read` que diga outro número).

## Regras de design (com a fonte)

- **O fingerprint são as amostras brutas, nunca uma descrição gerada.** Jemama & Kumar 2025; Kim & Jurgens 2026. `writer-setup` não gera perfil de estilo. O arquivo `voice/voice-fingerprint.md` é escrito por `writer-calibrate --fingerprint` a partir das amostras e das fontes extras que o autor passar (arquivos, URLs), cada padrão com um trecho literal (decisão do autor, 0.8.0, contra o que os papers dizem de descrição gerada; por isso fica fora da geração), e é gabarito do juiz: nunca entra no prompt de geração, nem no passe do humanizer (decisão do autor, 0.7.0).
- **5 amostras por canal, todas entram, cota igual de 1000 palavras fixas.** Wang et al. 2025 (plateau pressupõe exemplos presentes); Jemama (~1000 palavras). Por amostra: 200 palavras em parágrafos inteiros, abertura primeiro, fechamento depois. Nem número nem orçamento vão pro `config.json`.
- **Extração de opiniões lê a amostra inteira, uma por vez, até 10 candidatos.** Decisão do autor, confirmada em teste (18 confirmadas, 0 descartadas com leitura integral). Confirmação em lotes de até 5.
- **Amostras de um só conjunto por geração.** Wang et al.: mesma LLM varia de 96% a 20% entre canais. O canal é texto livre no pedido: conjunto com o mesmo nome se existir, senão o de mesmo `format` (curto/longo). Decisão do autor: canal não precisa estar configurado pra escrever.
- **Nunca selecionar amostras por tema.** Wang et al. (+Sim ctrl piorou). Seleção é por canal e cobertura estrutural.
- **Uma geração, por completion.** Jemama (completion 99,9%); Zeng & Nini 2026 (reescrita falhou). Nada de gerar neutro e re-estilizar.
- **Humanizer é camada do prompt, não passe de reescrita.** Entra antes das amostras; o que as amostras fazem e o que `corrections.md` registra sobrepõem. Não existe mais `voice/rules.md` (decisão do autor, 0.7.0).
- **Depois da geração há quatro edições e só elas** (decisão do autor, 0.12.0 a 0.13.0; checagem de fatos em 2026-12-27): o passe limitado do `humanizer` (só tells que `corrections.md` também rejeita, ou em taxa que nenhum autor sustenta de propósito; nunca acrescenta nem tira fato, nome, número, link ou afirmação; a lista de tells fixos fica no `writer-create`, Step 3), a checagem de fatos (`facts-and-examples.md`), o corte para caber no limite e, com brief, o corte de frase sem rastro. Elas só tiram ou corrigem; a checagem de fatos é a única que acrescenta, e só o aviso de exemplo hipotético, o link de um fato e o bloco de referências.
- **Pedidos que não são uma geração comum** (0.14.0): ditado em documento (`dictated-blocks.md`) e argumentos a partir de uma fonte (`argument-notes.md`) pulam o pipeline e dizem que juízes e humanizer não rodaram; mensagem em nome do autor (`short-messages.md`) e peça que ensina (`explanatory-pieces.md`) são gerações com regras extras; diagrama (`article-diagrams.md`) é um método de imagem. Nenhuma dessas referências guarda regra de voz de autor: isso é do workspace.
- **Humano é mais repetitivo que LLM.** Zeng & Nini. `guardrails.md` não manda variar vocabulário.
- **Correções acumuladas com explicação.** Cho et al. 2025 (TICL, explicações ~75% do ganho). `corrections.md` só cresce, nunca é resumido.
- **Juiz é outro modelo, pareado, sem nota absoluta.** Cho et al. (pareado 89%, absoluto 55%). Rodadas com ordem trocada. Só roda com `--eval` (decisão do autor: fora do fluxo padrão). O `style-judge` lê também `corrections.md`, pra saber o que o autor já rejeitou (decisão do autor, 0.6.0, sem paper: Cho et al. usam as correções pra gerar, não pra julgar); nenhum juiz lê `guardrails.md`. O `style-judge` confere também o draft contra `voice/voice-fingerprint.md`, o fingerprint do autor, e lista os desvios sem nota; as rodadas pareadas não usam o fingerprint (decisão do autor, 0.7.0, sem paper). O relatório é mostrado e não é gravado: nenhuma skill lia o histórico (decisão do autor, 0.6.0).
- **Discussão antes de escrever é opcional e acontece antes da geração.** Decisão do autor: o brief (tese, caso próprio, objeções, fontes) fecha antes; a geração continua sendo uma só. Texto é sempre autoral, nunca comentário das fontes; as fontes entram como apoio de um fato e no bloco de referências (decisão do autor, 2026-12-27; `authorship.md`).
- **Ideação é uma skill própria, `writer-ideate`, e termina num brief em arquivo.** Decisão do autor (0.13.0): pesquisa, escolha do tema e a discussão antes de escrever ficam fora do `writer-create`, que lê o brief com `--brief`. As fontes são do autor, em `ideation/sources.md` (Markdown, um `##` por fonte com `type`, `where`, `read`, `use`); `use: on-request` só entra quando o pedido nomeia a fonte (mentorias, dailies); fonte avulsa do pedido (PDF, Markdown, URL, pasta, texto colado) entra sempre e nunca é gravada no arquivo. Nada vai pro disco antes de o autor escolher; número de engajamento só quando lido na fonte; nome de pessoa privada ou cliente nunca entra em opção nem brief.
- **Eixos separados, reportados separados.** Nenhum paper combina. Sem veredito composto.
- **As posições do autor são de outro plugin.** Decisão do autor (0.5.0): o eis-writer não guarda opinion map nem FAQ. Posições, fatos e o USER.md vivem no `eis-personal-map` e chegam por `pmap-faq --lookup <tema> --type opinion [--user]`, contrato em `eis-writer/references/personal-map.md`. Sem o plugin instalado ou sem resultado, o texto não toma posição — mesmo comportamento de antes sem entrada no mapa. O eis-writer nunca escreve nada lá nem lê os arquivos dele direto.
- **Calibração é só de voz.** Decisão do autor: o loop comparativo grava em `corrections.md`. A correção chega como versão editada pelo autor ou como o que ele diz que está errado, nas palavras dele; corrigir um draft muda só aquele draft: o `writer-create` não grava nem oferece gravar, e o `writer-calibrate` roda só quando o autor pede (decisão do autor, 0.16.0, no lugar da de 0.6.0). Sempre com confirmação. O que o autor pensa é registrado no eis-personal-map, nunca aqui.

## Onde vive o estado

Nunca gravar dentro da pasta do próprio plugin.

A raiz de dados (`DATA_ROOT`) é uma pasta que o usuário escolhe. Não há default escondido. Toda skill segue `eis-writer/references/data-root.md` pra reencontrá-la, em cinco camadas: (1) `--data-root` ou path em prosa; (2) `${user_config.data_root}`, declarado em `plugin.json → userConfig` com `type: directory`, quando o host substitui (se a string literal aparecer, pula); (3) `config.json` com `"plugin": "eis-writer"` na pasta conectada (ou no diretório de trabalho, em host sem pasta conectada) ou um nível abaixo; (4) `EIS_WRITER_DATA_ROOT` ou path que o host guarda entre sessões (memória, arquivo de instruções do usuário); (5) pergunta, só em `--interactive` ou no setup. Fora disso, `BLOCKED`.

Por que não `${CLAUDE_PLUGIN_DATA}`: a doc oficial o descreve como diretório pra dependências e caches ([Plugins reference](https://code.claude.com/docs/en/plugins-reference#persistent-data-directory)), e a [arquitetura do Cowork](https://support.claude.com/en/articles/14479288-claude-cowork-architecture-overview) limita leitura e escrita de arquivos às pastas conectadas à sessão, o que exclui `~/.claude/`. Conteúdo do autor fica em pasta que ele possui e pode conectar. `userConfig` entra como camada complementar pra quem usa o Claude Code CLI; tem bugs abertos ([#39455](https://github.com/anthropics/claude-code/issues/39455), [#62442](https://github.com/anthropics/claude-code/issues/62442)) e não há garantia de substituição no Cowork, por isso nunca é a única fonte.

```
<DATA_ROOT>/
  AGENTS.md                    # aponta para os arquivos da pasta e guarda as User rules; do template no setup, nunca sobrescrito
  CLAUDE.md                    # aponta pro AGENTS.md; do template no setup, nunca sobrescrito
  config.json
  voice/
    samples/<canal>/*.md
    guardrails.md
    corrections.md
    voice-fingerprint.md       # padrões do autor, escritos pelo writer-calibrate --fingerprint; só o style-judge lê
  ideation/
    sources.md                 # fontes da ideação; o autor edita, do template no setup
    briefs/<YYYY-MM-DD>-<slug>.md  # um brief por tema escolhido; escrito pelo writer-ideate, lido pelo writer-create --brief
  drafts/<YYYY-MM-DD>-<slug>.md   # frontmatter da peça final (templates/draft.md do writer-create + frontmatter do config.json); sem canal no nome
  drafts/.before-edit.md       # só existe numa rodada de edição que também calibra: o draft como estava; apagado ao fim da rodada
  .eval-positions.md           # só com --eval; bloco de posições que o juiz confere, sobrescrito a cada run
```

Todo estado é texto simples: JSON só para `config.json`; o resto é Markdown com frontmatter YAML.

## Perguntas ao usuário

- Idioma nunca é perguntado.
- Toda pergunta ou seletor vem precedido de uma ou duas frases dizendo por que. No Cowork, texto entre chamadas de ferramenta não aparece; contexto antes de um seletor vai por `send_user_message`.
- Ideate pergunta só uma coisa: qual opção o autor escolhe (e o que a discussão antes de escrever pede). Nada é gravado antes da escolha.
- Setup pergunta: onde gravar, quais canais, quais 5 textos por canal. Não pergunta nada sobre estilo nem sobre orçamento.
- Calibrate pergunta: confirmar ou ajustar os pares que o agente extraiu. Nunca grava correção sem confirmação. O modo `--fingerprint` é silencioso e não pergunta (decisão do autor, 0.10.0).

## Sub-agentes

Sub-agentes de plugin ignoram `mcpServers`, `permissionMode` e `hooks` ([Subagents › frontmatter](https://code.claude.com/docs/en/sub-agents)). Não listam `tools`; herdam da sessão e ficam somente-leitura via `disallowedTools`. Os juízes (`style-judge`, `opinion-judge`) devem rodar num modelo diferente do gerador; a skill passa o modelo de `config.json → judgeModel` ao invocar. Os juízes levam `omitClaudeMd: true` (v2.1.271+) pra não carregar o CLAUDE.md do projeto do usuário, que poderia enviesar o julgamento; tudo que precisam vem do brief.

## Fontes da doc oficial usadas

Verificadas em 2026-09-20. Em dúvida, a doc online vence este arquivo.

- [Plugins reference](https://code.claude.com/docs/en/plugins-reference): schema do `plugin.json`, `userConfig`, `${CLAUDE_PLUGIN_ROOT}`, `${CLAUDE_PLUGIN_DATA}`.
- [Skills](https://code.claude.com/docs/en/skills): campos de frontmatter; quais funcionam fora do Claude Code (`name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools`).
- [Agent Skills spec](https://agentskills.io/specification): `description` ≤ 1024, `name` ≤ 64 e igual ao nome da pasta.
- [Subagents](https://code.claude.com/docs/en/sub-agents): frontmatter de agentes, campos ignorados em plugin subagents, `omitClaudeMd`.
- [Cowork architecture overview](https://support.claude.com/en/articles/14479288-claude-cowork-architecture-overview): acesso a arquivos limitado às pastas conectadas.

## Adiado

- `style-scorer` (script estilométrico: TF-IDF char n-grams, embedding, TTR). O relatório de eval mostra o eixo como `pendente` até existir.

## Testes de conformidade

`maintainers/eis-writer/tests/invariants.md` lista as propriedades que precisam continuar verdadeiras depois de qualquer reescrita. Um agente que **não escreveu** o plugin (sub-agente limpo ou sessão separada) lê as invariantes e os arquivos indicados e responde PASS/FAIL por item com evidência. Instruções em `maintainers/eis-writer/tests/README.md`. O que um script prova fica no `validate.sh`, não nas invariantes.

- Quem altera uma regra citada numa invariante roda o juiz antes de considerar a alteração pronta.
- Regra nova que, se violada, quebraria usuários ou outros plugins entra em `invariants.md`; redação, datas e fatos mecânicos não entram.
- Antes de entregar uma versão: `validate.sh` (estático) e o juiz de invariantes.

## Versionamento e validação

- Versão em `eis-writer/plugin.json` (manifesto Agent Plugins) e em `eis-writer/.claude-plugin/plugin.json`, sempre iguais; bump semver a cada entrega.
- `bash maintainers/eis-writer/scripts/validate.sh`, a partir da raiz do repositório, roda as checagens estáticas (frontmatter, YAML estrito, tamanho da description, campos de skills, agentes e manifestos, estrutura, paths citados, placeholders, lugar do estado, paths de máquina, versões iguais).
- `maintainers/scripts/check-sensitive.sh` roda antes de qualquer push (também é o hook de pre-push do repositório).
