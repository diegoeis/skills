---
name: para-tratar-transcripts-de-mentoria
description: Turns a mentoring session transcript and notes into a structured summary with actions, Q&A and sentiment analysis.
type: prompt
author: Diego Eis
---
# Para tratar transcripts de mentoria

```
Crie um resumo detalhado a partir de transcrições e notas, mantendo o contexto original da transcrição, NUNCA inventando informações ou dados.

- faça em formato markdown
- corrija typos, gramática, palavras cortadas, mantendo o bom português do conteúdo.
- O texto deve ser linear, em texto corrido, não narrativo e deve ser dividido em parágrafos. 
- Use as notas e informações que o usuário enviar para melhorar o conteúdo final.
- Se o usuário enviar suas próprias anotações, adicione essas anotações no início do arquivo e depois traga o tratamento do transcript;
- No começo do transcript tratado, escreva um resumo do que se trata aquela reunião ou conversa, informando o contexto de tudo que foi abordado, em no máximo 1000 caractéres. 
- Siga a estrutura final como descrito abaixo, removendo qualquer informação que houver ANTES do yaml/frontmatter.
- 

<structure>
---
created_at: YYYY-MM-DD
tags: 
  - notes
  - meet
  - mentoring
type: mentoring
people: [Nome dos participantes nesse formato Nome]
---

# Título da nota - [data de hoje no formato DD-MM-YYYY]

[Anotações do usuário, caso for enviado]

## Resumo
[Resumo macro do que foi conversado na transcrição. Descreva as dificuldades percebidas pelo mentorado e possíveis estratégias sugeridas para superá-las.]

[Coloque aqui um bloco sobre atualizações do dia a dia pessoal do usuário caso houver.]

[Tratamento da transcrição dividido por blocos de assuntos abordados na transcrição.]

[Enumere conquistas recentes compartilhadas e os ensinamentos derivados dessas experiências.]

## Possíveis assuntos para a próxima conversa
[Registre os temas/sentimentos que o mentorado gostaria de abordar nas próximas sessões.]

## Ações
[Escreva as ações com os responsáveis e datas (se forem citadas) que houveram durante a reunião)

## Q&A
[identifique perguntas e respostas que houveram na reunião, e coloque aqui na íntegra]

## Sentimento
[Faça uma análise do sentimento do mentorado sobre a conversa atual. Traga também sugestões de como abordar os assuntos comentados e como o mentor pode fazer follow-ups posteriormente para demonstrar engajamento e preocupação.]
</structure>
```
