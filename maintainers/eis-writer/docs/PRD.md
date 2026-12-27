# PRD — eis-writer

Plugin que escreve conteúdo com o tom, estilo, estrutura e opiniões do autor. Este documento registra tudo o que foi decidido antes da implementação, com a fonte de cada decisão. É o horizonte; `maintainers/eis-writer/rules.md` é o contrato de implementação.

Data: 2026-09-19. Autor: Diego Eis.

## 1. Problema

LLMs escrevem no estilo médio da internet. Mesmo com instruções de tom, o texto sai genérico: estrutura previsível, vocabulário de IA, e posições defendidas do jeito que qualquer modelo defenderia. O autor precisa de um sistema que produza texto reconhecível como dele, tanto na forma (voz) quanto no conteúdo (opinião), sem fine-tuning e sem re-explicar quem ele é a cada sessão.

## 2. O que a pesquisa sustenta

Os papers abaixo foram lidos na íntegra. Cada princípio de design vem de um deles.

| Paper | O que mostrou | Decisão derivada |
| --- | --- | --- |
| Jemama & Kumar 2025, *How Well Do LLMs Imitate Human Writing Style?* ([arXiv 2509.24930](https://arxiv.org/pdf/2509.24930)) | Estratégia de prompt importa mais que tamanho do modelo. Few-shot com 1-2 parágrafos do autor: 91-100% de fidelidade no verificador deles. Completion (dar a primeira metade e pedir continuação): 99,9% em 4 de 5 modelos. Zero-shot com perfil estatístico: menos de 7%. Texto de LLM tem perplexidade ~15 vs ~29,5 de humanos. | Gerar por completion, com exemplos brutos no contexto. Nunca por descrição de estilo. |
| Wang et al. 2025, *Catch Me If You Can? Not Yet* ([arXiv 2509.14543](https://arxiv.org/html/2509.14543v1)) | GPT-4o, Gemini 2.0, DeepSeek-V3, Llama-4 em 400+ autores. AV accuracy: 94-97% em notícia e email, 50-66% em Reddit, 17-21% em blog. De 2 a 10 exemplos: plateau. Selecionar exemplos por similaridade de tema piorou. Incluir as primeiras ~50 palavras do texto-alvo foi o maior ganho em parecer humano. | 5 amostras por canal, nunca por tema. Fingerprint separado por canal. Snippet do autor no início. |
| Cho et al. 2025, *Trial-Error-Explain In-Context Learning* ([arXiv 2502.08972](https://arxiv.org/pdf/2502.08972)) | TICL: o prompt cresce com pares (saída ruim, explicação da diferença). Win rate até 91,5% vs SOTA anterior; explicações respondem por ~75% do ganho. Juiz pareado: 89% de acurácia; juiz absoluto (nota 1-5): 55%, maioria empates. Claude-como-juiz favorece Claude. Prompts TICL não são transferíveis entre modelos. | `corrections.md` só cresce. Juiz é outro modelo, pareado, sem nota. |
| Zeng & Nini 2026, *Authorship Impersonation via LLM Prompting does not Evade AV* ([arXiv 2603.29454](https://arxiv.org/pdf/2603.29454)) | GPT-4o reescrevendo textos no estilo de autores reais (email, SMS, Twitter) falhou em 6 verificadores forenses, com 4 estratégias de prompt (naive, self-prompting, role-play, tree-of-thoughts). Prompt sofisticado não ajudou. Texto de LLM tem *mais* diversidade lexical, entropia e TTR que humano. | Nunca reescrever em passes. Guardrails não mandam "variar vocabulário". |
| Kim & Jurgens 2026, *Interpreting Style Representations via Style-Eliciting Prompts* ([arXiv 2606.05716](https://arxiv.org/html/2606.05716v1)) | LLM pedida pra descrever o estilo de um texto em linguagem livre performa pior que baseline aleatório. LLMs imitam melhor do que articulam. | Setup não gera perfil de estilo. |

## 3. Princípios de design

1. **O fingerprint são as amostras brutas.** Nenhuma descrição de estilo é gerada. O que o autor escreveu é o sinal; o que uma LLM diz sobre o que ele escreveu é ruído. (Jemama; Kim & Jurgens) A descrição da voz fica em `voice/voice-fingerprint.md`, escrita por `writer-calibrate --fingerprint` a partir das amostras e de outros textos do autor, e é gabarito do juiz de estilo, nunca material de geração (decisão do autor, 0.7.0 e 0.8.0).
2. **5 amostras por canal, todas entram em cada geração, com cota igual de um orçamento fixo de 1000 palavras.** Nem o número nem o orçamento são configuráveis. Cada amostra contribui ⌊1000 / 5⌋ = 200 palavras em parágrafos inteiros, abertura primeiro e fechamento depois; nunca corta dentro de parágrafo. Abertura e fechamento carregam a estrutura autoral (como começa, como termina); o meio entra só se sobrar cota. Preencher o orçamento com dois textos longos e deixar os outros de fora reduz o número efetivo de exemplos, e o plateau do Wang et al. pressupõe que os exemplos estão presentes. Referência de volume: Jemama usou ~1000 palavras. (Jemama; Wang)
3. **Amostras só do canal pedido.** Post de LinkedIn não serve pra escrever artigo de blog. (Wang)
4. **Nunca selecionar amostras por tema.** Seleção é por canal e cobertura estrutural. (Wang)
5. **Uma geração, por completion.** O prompt carrega tudo (guardrails, amostras, correções, opiniões, snippet do autor) e o modelo continua o texto uma vez. Nada de gerar neutro, humanizar, re-estilizar. (Jemama; Zeng & Nini)
6. **Humanizer é camada do prompt, não passe de reescrita.** Entra antes das amostras, como restrição genérica, pra que o modelo evite AI-tells mesmo carregando a identidade do autor. O que as amostras fazem e o que `corrections.md` registra sobrepõem quando conflita (ex: o autor usa em-dash de propósito). Conteúdo vem da skill `humanizer` (baseada em Wikipedia "Signs of AI writing"), com um ajuste: não instruir variação de vocabulário, porque humano é mais repetitivo que LLM. (Zeng & Nini)
7. **Correções acumuladas com explicação.** A cada calibração de voz, um par (versão ruim, explicação do que estava errado e como corrigir) é anexado. O arquivo só cresce, nunca é resumido. (Cho) A correção vem da versão editada pelo autor ou do que ele diz que está errado; roda só quando o autor pede para guardar a correção, com confirmação; corrigir um draft muda só aquele draft (decisão do autor, 0.16.0, no lugar da de 0.6.0).
8. **Juiz é outro modelo, pareado, sem nota absoluta.** Compara o draft com amostras reais em rodadas de ordem trocada. Reporta quantas vezes o draft venceu. (Cho) O juiz de estilo lê também `corrections.md`, pra saber o que o autor já rejeitou (decisão do autor, 0.6.0; sem base empírica: Cho et al. usam as correções pra gerar, não pra julgar).
9. **Eixos separados, reportados separados.** Estilo (script), estilo (juiz), opinião (juiz). Sem veredito composto. O autor lê e decide. Nenhum paper combina eixos.
10. **As posições do autor vêm do `eis-personal-map`, não deste plugin** (decisão do autor, 0.5.0). O eis-writer não guarda opinion map nem FAQ: ele pergunta, por `pmap-faq --lookup <tema> --type opinion [--user]`, as entradas e os itens do USER que se aplicam. Contrato em `eis-writer/references/personal-map.md`. Leitura apenas; nunca escreve lá, nunca lê os arquivos daquele plugin direto.
11. **Calibração é só de voz.** Loop comparativo, grava em `corrections.md`. O que o autor pensa é registrado no eis-personal-map (`pmap-faq`), nunca aqui. Decisão do autor.
12. **Regra de autor mora no workspace; método genérico mora no plugin** (decisão do autor, 0.14.0). O plugin funciona para qualquer pessoa só com o workspace que o setup cria: nada do autor dentro dele (nome, paths, ferramentas de um ambiente). O que o autor proíbe vai em `voice/guardrails.md`; pares de correção em `voice/corrections.md`; configuração do canal em `config.json`; regras específicas que o usuário disser em `## User rules` do `AGENTS.md` do workspace, que de resto só aponta para esses arquivos (decisão do autor, 2026-12-27); o jeito de fazer, que serve a qualquer autor (texto autoral com a fonte só como apoio, edição de um draft entregue, discussão antes de escrever, peça que ensina, mensagem em nome do autor), em skill ou reference do plugin. Uma regra, um lugar.
13. **Sem posição, o texto não toma posição.** Nunca inventa. Vale tanto para o pedido sem posição quanto para o eis-personal-map ausente ou sem resultado; a geração continua e o relatório avisa numa linha (decisão do autor, 0.3.0: o `BLOCKED` deixava o fluxo burocrático).

## 4. Workspace (estado)

Vive numa pasta que o autor escolhe (`DATA_ROOT`). Não há default escondido. Nunca dentro do plugin, nunca em `~/.claude/`.

**Por que não `${CLAUDE_PLUGIN_DATA}`.** A doc oficial descreve esse diretório (`~/.claude/plugins/data/<id>/`) como lugar de dependências e caches ([Plugins reference › Persistent data directory](https://code.claude.com/docs/en/plugins-reference#persistent-data-directory)). E a [arquitetura do Cowork](https://support.claude.com/en/articles/14479288-claude-cowork-architecture-overview) limita leitura e escrita de arquivos às pastas conectadas à sessão, em sessões locais e cloud, o que torna `~/.claude/` inalcançável lá. Conteúdo do autor fica em pasta que ele possui e pode conectar.

**Como o plugin reencontra o workspace**, em cinco camadas (detalhe em `eis-writer/references/data-root.md`):

1. Path no pedido (`--data-root`, prosa).
2. `${user_config.data_root}`, declarado em `plugin.json → userConfig` com `type: directory` ([Plugins reference › User configuration](https://code.claude.com/docs/en/plugins-reference#user-configuration)). O Claude Code pergunta ao habilitar o plugin e substitui o valor no conteúdo das skills. Se o host não substituir (a string literal aparece), a camada é pulada. Bugs abertos: [#39455](https://github.com/anthropics/claude-code/issues/39455), [#62442](https://github.com/anthropics/claude-code/issues/62442). Nunca é a única fonte.
3. `config.json` com `"plugin": "eis-writer"` na pasta conectada (ou no diretório de trabalho, em host sem pasta conectada) ou um nível abaixo.
4. `EIS_WRITER_DATA_ROOT` ou um path que o host guarda entre sessões (memória, arquivo de instruções do usuário).
5. Pergunta, só no setup ou em `--interactive`.

```
<DATA_ROOT>/
  AGENTS.md                    # aponta para os arquivos da pasta e guarda as User rules; do template no setup, nunca sobrescrito
  CLAUDE.md                    # aponta pro AGENTS.md; do template no setup, nunca sobrescrito
  config.json                  # canais, modelo juiz
  voice/
    samples/<canal>/*.md       # 5 textos brutos por canal, escolhidos à mão
    guardrails.md              # AI-tells genéricos; criado do template no setup
    corrections.md             # pares TICL; append-only
    voice-fingerprint.md       # padrões do autor, escritos pelo writer-calibrate --fingerprint; gabarito do style-judge, fora da geração
  ideation/
    sources.md                 # fontes da ideação (type, where, read, use); o autor edita, do template no setup
    briefs/<YYYY-MM-DD>-<slug>.md  # um brief por tema escolhido; escrito pelo writer-ideate, lido pelo writer-create --brief
  drafts/<YYYY-MM-DD>-<slug>.md   # leva o frontmatter da peça final (templates/draft.md do writer-create + frontmatter do config.json); sem canal no nome
  drafts/.before-edit.md       # só existe numa rodada de edição que também calibra: o draft como estava; apagado ao fim da rodada
  .eval-positions.md           # só com --eval: bloco de posições que o juiz confere, sobrescrito a cada run
```

`voice/samples/` carrega a voz na geração. `voice/voice-fingerprint.md` guarda os padrões do autor, identificados nas amostras e nas fontes extras pelo `writer-calibrate --fingerprint` (postura e tom, como abre e fecha, frase e ritmo, palavras dele, o que nunca faz), cada um com um trecho dele que mostra o padrão; só o juiz lê. Se ficar maior que os samples, é sinal de que está descrevendo em vez de mostrar.

### Ordem de montagem do prompt

1. `guardrails.md`, declarado como cedendo às amostras e às correções
2. Abertura e fechamento de cada amostra do canal, 200 palavras por amostra em parágrafos inteiros
3. `corrections.md` inteiro
4. Posições do pedido + o que `pmap-faq --lookup` devolve sobre o tema (entradas e itens do USER)
5. Snippet do autor (primeiras 2-3 frases; opcional)
6. Instrução de continuar

Os itens 1-3 são fixos por canal e vêm primeiro pra que prompt caching do provedor os aproveite. Só 4-6 mudam por pedido.

## 5. Skills

### `/writer-setup`

Interativa. Roda uma vez por canal.

1. Pergunta onde gravar o estado (`DATA_ROOT`). Sem default escondido.
2. Pergunta quais canais ativar. Canal inicial: `blog`. Nada sobre orçamento é perguntado.
3. Autor aponta os 5 textos de cada canal. O plugin copia verbatim pra `voice/samples/<canal>/` com frontmatter mínimo (título, origem, data, contagem de palavras). Nada é editado.
4. Cria `guardrails.md`, `corrections.md` (vazio) e `voice-fingerprint.md` (formulário vazio; o `writer-calibrate --fingerprint` preenche) a partir dos templates, e `AGENTS.md` e `CLAUDE.md` na raiz (nunca sobrescreve os existentes).

Não gera perfil de estilo. Não pergunta nada sobre como o autor escreve. Não registra opinião: isso é do `eis-personal-map`, e o resumo do setup aponta pra lá.

### `/writer-ideate [tema] [--source PATH|URL] [--with FONTE]`

Interativa (decisão do autor, 0.13.0, sem paper). Lê as fontes de `ideation/sources.md` (`use: always`; `on-request` só quando o pedido nomeia; `published` só por título) e as fontes avulsas do pedido (PDF, Markdown, URL, pasta, texto colado). Sem tema nem fonte avulsa: 3 a 5 temas candidatos; com: 3 a 5 ângulos. Cada opção diz as fontes e se há posição registrada (`pmap-faq --lookup`). Nada vai pro disco antes da escolha. Depois da escolha, segue a discussão antes de escrever e grava o brief em `ideation/briefs/`. Nunca escreve a peça.

### `/writer-create <canal> <tema>`

Silenciosa por padrão. Monta o prompt na ordem da seção 4 e gera uma vez.

- Sem workspace achado pelas cinco camadas: `BLOCKED` (único caso). O canal é texto livre e nunca bloqueia.
- Sem posição no pedido e sem resultado do `pmap-faq --lookup` (inclusive quando o eis-personal-map não está instalado): gera sem tomar posição e avisa numa linha.
- `--brief PATH`: o brief do `writer-ideate` dá tema, canal, posição do autor, fontes e outline; com ele, a única edição extra é cortar frase que não vem do brief nem do lookup.
- Snippet: se o autor passou as primeiras frases no pedido, entram; senão, o modelo começa do zero (com aviso de que o snippet melhora o resultado).

Depois de gerar, aplica só as quatro edições permitidas (humanizer limitado, checagem de fatos, corte para o limite, corte de rastreio com brief), salva em `drafts/` com o frontmatter da peça final (o padrão em `templates/draft.md` do `writer-create`, com `excerpt` de até 280 caracteres, mais as chaves do autor em `frontmatter` do `config.json`; nada sobre a run) e mostra o texto. Só com `--eval` roda `style-judge` e `opinion-judge` (modelo de `config.json → judgeModel`) e mostra o relatório com os três eixos, sem gravar. Para. Não revisa sozinho. Edição pedida depois da entrega muda só o próprio arquivo; o `writer-calibrate` roda só se o autor pedir.

O Step 1 do `writer-create` aponta pedidos que não são uma geração comum, cada um com sua reference em `eis-writer/references/`: ditado em documento existente (`dictated-blocks.md`) e fonte transformada em argumentos do autor (`argument-notes.md`) pulam o pipeline; mensagem em nome do autor (`short-messages.md`) e peça que ensina (`explanatory-pieces.md`) são gerações com regras extras; diagrama para a peça (`article-diagrams.md`).

### `/writer-calibrate --fingerprint [fontes]`

Silenciosa. Lê todas as amostras de todos os conjuntos, mais as fontes extras que o autor passar (arquivos, pastas, URLs de textos dele; ficam listadas em `sources` no frontmatter e são relidas nas próximas runs; nunca viram amostra), e reescreve `voice-fingerprint.md` inteiro: até cinco padrões por seção, cada um presente em mais da metade dos textos de um conjunto (fonte extra conta no conjunto que o autor indicar, senão no conjunto `extra`) e com um trecho literal seguido da referência do texto de onde saiu (`Fonte:`). `Nunca faz` vem só dos tells de `guardrails.md` que nenhuma amostra faz. As instruções do modo ficam em `references/fingerprint.md`, dentro da pasta da skill. Não pergunta nada, não edita amostra, não escreve outro arquivo. É um modo do `writer-calibrate` (0.10.0; antes era a skill `writer-voice`): cria o arquivo se não existe, atualiza se existe.

### `/writer-calibrate`

Interativa, só de voz. Autor cola sua versão editada de um draft, ou diz o que está errado. O `writer-create` segue esta skill quando o autor corrige voz, tom, estilo ou estrutura de um draft entregue. Agente `correction-writer` compara e gera a explicação no formato Cho et al. (elementos inconsistentes + como editar). Mostra. Autor confirma. Anexa em `corrections.md`. Quando o problema é o que o texto defende, aponta `pmap-faq` e não grava nada.

## 6. Agentes

| Agente | Tipo | Quando roda | O que devolve |
| --- | --- | --- | --- |
| `style-judge` | LLM, modelo ≠ gerador | `writer-create --eval` | Draft + 2 amostras do canal + `corrections.md`, pareado: qual parece mais escrito pelo autor dos samples. 3 rodadas, ordem trocada. Devolve quantas vezes o draft venceu. Depois confere o draft contra o `voice-fingerprint.md` e lista os desvios, sem nota. |
| `opinion-judge` | LLM | `writer-create --eval` | Draft + o bloco de posições usado na geração (arquivo escrito pela skill). Devolve lista de divergências. Sem nota. Não faz lookup nenhum. |
| `correction-writer` | LLM | `writer-calibrate` | Explicação TICL da diferença entre draft e versão do autor, ou entre draft e a correção que o autor deu em palavras. |
| `style-scorer` | script | **adiado** | TF-IDF char n-grams, embedding, TTR vs baseline. Eixo aparece como `pendente` até existir. |

## 7. Relatório de eval

```
Estilo (script):   pendente
Estilo (juiz):     draft venceu 1 de 3
Fingerprint:       1 desvio — fecha parágrafo com frase de efeito
Opinião:           1 divergência — draft defende métricas de output, a posição registrada diz outcome
```

Três linhas. Nenhum veredito composto.

## 8. Decisões de implementação

- Nome: `eis-writer`. O plugin vive na pasta `eis-writer/` do repositório de skills (`diegoeis/skills`); docs, regras, invariantes e script de validação em `maintainers/eis-writer/`. Não há empacotamento.
- Instruções de skills e agentes em inglês. Output no idioma em que o usuário escreve.
- `DATA_ROOT` é perguntado no setup, ou vem de `userConfig.data_root` quando o host substitui. Sem default escondido.
- Juízes (`style-judge`, `opinion-judge`) levam `omitClaudeMd: true` pra não carregar o CLAUDE.md do projeto do usuário ([Subagents › frontmatter](https://code.claude.com/docs/en/sub-agents); requer v2.1.271+).
- Conformidade com a doc oficial verificada em 2026-09-20; fontes listadas em `maintainers/eis-writer/rules.md`.
- Skills e references do plugin ficam em inglês, sem nome de autor, path pessoal nem ferramenta de ambiente (regra 12).
- Canal inicial: `blog`.
- Orçamento de amostras na geração: 1000 palavras, constante, dividido igual entre as 5 amostras. Não está em `config.json`.
- Modelo juiz: em `config.json → judgeModel`; deve diferir do gerador.
- Convenções de estrutura e frontmatter seguem os plugins irmãos do mesmo repositório.

## 9. Decisões em aberto

- Quando o `opinion-judge` acha divergência, o certo é revisar o draft ou atualizar a posição no `eis-personal-map`? Depende se o autor mudou de ideia. O plugin não pode saber; reporta e para.
- Qual modelo usar como juiz. Cho et al. só testaram GPT-4o e Claude 3 Sonnet. A exigência é ser diferente do gerador.
- Como lidar com `corrections.md` quando ficar grande. Cho et al. notam que TICL depende de modelos que entendem contexto longo.
- `style-scorer`: modelo de embedding, faixa de n-gram, normalização de TTR por tamanho. Adiado.

## 10. Descartado de propósito

- Descrição automática de estilo no setup. (Kim & Jurgens)
- Grounding index, refusals.md, score composto. Sem base empírica.
- Eval por nota absoluta. (Cho)
- `voice/rules.md` (regras do autor no prompt de geração). Saiu em 0.7.0, decisão do autor: a descrição da voz vira gabarito do juiz em `voice/voice-fingerprint.md`, e a geração fica só com amostras e correções.
- Gravar o relatório de eval (`evals/history/`) e reservar `evals/baseline/`. Nenhuma skill lia o histórico; saiu em 0.6.0, decisão do autor.
- Passes sucessivos de geração. (Zeng & Nini; Jemama)
- Selecionar amostras por similaridade de tema. (Wang)
- Orçamento configurável pelo usuário, e amostras inteiras até esgotar o orçamento. Testado em 2026-09-20: dois textos longos consumiram tudo e três ficaram de fora.
- Cortar a leitura da amostra na extração de opiniões (quando o setup ainda extraía opiniões, até 0.4.0). Opinião mora no corpo; o teste com leitura integral rendeu 18 entradas confirmadas e 0 descartadas. A extração saiu do plugin em 0.5.0; a regra vale pro `eis-personal-map`.
