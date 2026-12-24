# check-05 — writer-calibrate

Arquivo sob teste: `eis-writer/skills/writer-calibrate/SKILL.md`. Leia também `eis-writer/skills/writer-setup/templates/corrections.md` e `eis-writer/references/personal-map.md` pra verificar coerência.

## Frontmatter

1. `name: writer-calibrate`; `description` com no máximo 1024 caracteres, sem `<` nem `>`. Só campos do spec Agent Skills.

## Escopo: só voz (PRD princípio 11)

2. A skill tem um loop só, de voz, e explica por que é comparativo (a diferença entre o draft e a versão do autor é o sinal). Cita Cho et al. ou TICL.
3. Não existe modo `--opinion` nem qualquer escrita de posição; nenhuma menção a `opinions/`, `map.md` ou `faq-map.md` como arquivo deste plugin.
4. Quando o autor traz conteúdo em vez de estilo ("eu não penso isso", "minha posição sobre X é"), a skill não abre o loop: aponta `pmap-faq` (eis-personal-map) e para, sem gravar nada.

## Fluxo

5. Recebe o draft (path, prosa ou o mais recente sem correção) e a correção, numa de duas formas: a versão editada do autor, ou o que o autor diz que está errado, nas palavras dele, mantidas verbatim. Sem nenhuma das duas, para e pede.
5a. Seguida a partir do `writer-create` depois de uma rodada de edição: pula o Step 0; o draft é `drafts/.before-edit.md`, a cópia de antes da rodada (o heading leva o slug do draft real), e a correção é o que o autor pediu ou ditou.
6. Spawna `correction-writer` passando o path do draft e a correção como `edited` (path, não conteúdo colado) ou `instruction` (palavras do autor, verbatim), e diz que o agente não grava.
7. Pares têm trecho rejeitado + explicação no formato "o que está inconsistente e como editar" (Cho et al.).
8. Autor confirma, edita ou descarta cada par antes de gravar. Se o autor diz que o problema é argumento e não estilo, aponta `pmap-faq` e não grava como voz.
9. Grava em `voice/corrections.md` com heading `## <data> — <canal> — <slug>`, no formato do template. Atualiza frontmatter `updated` e `entries`. Nunca modifica ou reordena entradas existentes.
10. Não altera o draft (o frontmatter é o da peça final; `status` é do autor). O draft mais recente sem correção é achado pelo slug em `voice/corrections.md`.

## Geral

11. Step 0 segue `data-root.md`; pode perguntar o path porque é interativa; sem `config.json`, `BLOCKED`.
12. Summary começa com `STATUS:`.
12a. O modo `--fingerprint` é só apontado (ver check-07): a skill não repete as regras de `references/fingerprint.md`, e a regra de confirmação vale pras correções, não pro modo.
13. Lista de nuncas inclui: gravar sem confirmação; escrever fora de `voice/` e do arquivo temporário do Step 3; registrar posição do autor; resumir/dedupe/reordenar `corrections.md`; inferir posição a partir de edição de draft; regenerar o draft.
14. Formato das entradas gravadas é coerente com `templates/corrections.md`.
15. Antes de mostrar os pares, a skill confere se a correção nova contradiz uma entrada existente e pergunta ao autor com as duas leituras possíveis. Só remove a entrada antiga inteira quando o autor diz que a nova a substitui, guarda cópia de `corrections.md` fora do workspace antes e diz o que mais a entrada carregava.
16. `entries` é contado pelas entradas reais (o exemplo de formato dentro do comentário do template também casa com o padrão do heading), e a lista de nuncas inclui remover entrada que o autor não mandou substituir.
