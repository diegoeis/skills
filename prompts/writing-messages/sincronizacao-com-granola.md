---
name: sincronizacao-com-granola
description: Syncs today's meeting notes and transcripts from Granola into a folder of markdown notes (e.g. an Obsidian vault), following a note template and skipping meetings already synced. Requires a Granola account.
type: prompt
author: Diego Eis
---
# Sincronização com Granola

Pegue todos os transcripts e notas do meu Granola do dia de hoje e salve na minha pasta de notas em markdown (por exemplo, um vault Obsidian) seguindo estas regras. Requer uma conta no Granola e acesso a ele por API ou conector MCP.

Entenda as variáveis abaixo para serem usadas de forma correta durante o processo.

Preencha antes de usar:

VAULT_FOLDER = <caminho-da-pasta-de-notas>
NOTE_TEMPLATE = <caminho-do-seu-template-de-nota-de-reunião>
TIMEZONE = <seu-fuso-horário, ex.: America/Sao_Paulo>
MEU_NOME = <seu-nome>

1. **Identificar as reuniões**

Para capturar, utilize a API para fazer essa captura, e se não funcionar, utilize o conector disponível para isso. 

Se usar a API, leia a chave da variável de ambiente `GRANOLA_API_KEY` (nunca a escreva no prompt nem em arquivos versionados).

Use o Granola MCP (list_meetings com time_range: this_week e involvement.captured_by_me: true) e filtre todas as reuniões cuja data seja hoje (no fuso `TIMEZONE`).
Para cada uma, puxe detalhes com get_meetings (summary + participantes) e transcript com `get_meeting_transcript`.

Não tente listar todas as notas do vault ou da raíz do vault. basta ver quais reuniões foram já sincronizadas hoje, fazendo `grep -r "granola_id: {uuid}"` na raiz do vault `${VAULT_FOLDER}` (incluindo subpastas).

utilize isso na deduplicação também.

2. **Deduplicação (antes de escrever qualquer coisa)**

Se já existir arquivo com esse `granola_id`, pule essa reunião (nota E transcript) sem sobrescrever. Reporte quais foram puladas no final.

Só processe as que não existem ainda.

3. **Ler o template**

Leia o arquivo `NOTE_TEMPLATE` e siga a estrutura fielmente (YAML + seções). Se você não tiver um template, use a estrutura descrita no passo 5.

Ao seguir o template, pode ser que o granola traga os trascripts colocando colocando:
```
**System audio (Nome da Pessoa):** Frase.
**Microphone:** Frase.
```

Se isso acontecer, faça substituição:
```
**Nome da Pessoa:** Frase.
**MEU_NOME:** Frase.
```

4. **Nome dos arquivos**

Sanitize o título da reunião trocando / por - e removendo outros caracteres inválidos de filesystem (\ : * ? " < > |).

Nota principal e transcript devem ter exatamente o mesmo nome base (só muda o sufixo do transcript). O título de primeiro nível da nota que aparece logo após o YAML, deve seguir exatamente o nome.

Nota: `${VAULT_FOLDER}/{nome-sanitizado} - YYYY-MM-DD.md`

Transcript: ${VAULT_FOLDER}/transcripts/YYYY-MM/{nome-sanitizado} - YYYY-MM-DD - transcript.md

5. **Criar a nota principal na raiz de `VAULT_FOLDER`**

Preencha o YAML do template com:

- people: participantes como wikilinks, exceto eu (`MEU_NOME`)
- created: data da reunião em YYYY-MM-DD
- transcript: wikilink [[{nome-sanitizado} - transcript]]
- granola_id: UUID real da reunião
- granola_url: https://notes.granola.ai/d/{granola_id}
- Corpo interpretando summary + transcript:
- Resumo: bulletpoints com principais pontos (até 100 palavras).
- Small-talks: só se houver, senão diga que não teve.
- Anotações: só se houver notas manuais no summary.
- Assuntos: um bloco ### por tópico com parágrafo detalhado + bullets. Cada tópico tem #### Perguntas e Respostas do tópico (até 5 reais + 3 minhas relevantes) e #### Ações e decisões relacionadas ao tópico (- [ ] responsável - descrição - YYYY-MM-DD).
- Análise Matt Mochary (opcional; remova se não usa o método): receios não explícitos divididos por pessoa; análise da reunião com comportamentos concretos (positivos e obstáculos, citando trechos do transcript); 5 A's (Aware, Accept, Appreciate, Apologize, Act) em bullets, orientados a como eu devo receber o feedback.

6. **Criar o transcript**

Crie a pasta transcripts/YYYY-MM/ se não existir.
YAML (adapte aos campos do seu template):
```yaml
---
  created: YYYY-MM-DD
  type: transcript
  granola_url: https://notes.granola.ai/d/{granola_id}
  granola_id: {granola_id}
  tags: <suas-tags>
---
```

Corpo: 
```markdown
# {título original} - YYYY-MM-DD - transcript 
**Speaker:** em negrito, cada fala em parágrafo separado, texto verbatim do Granola.
```

7. **Entrega**
Ao final, liste os caminhos de todos os arquivos criados (use a ferramenta de entrega de arquivos do seu agente, se houver).
Liste quais reuniões foram puladas por já existirem (com o granola_id).

**Regras invioláveis:**
- Não invente participantes, datas, ações ou trechos que não estejam no summary/transcript.
- Campo do YAML sem informação: deixe vazio, não fabrique.
- Nunca sobrescreva arquivo existente. A checagem é por granola_id, não por nome.
- Se houver ambiguidade (ex: reunião sem título), pergunte antes de criar.
