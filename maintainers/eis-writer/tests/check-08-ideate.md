# check-08 — writer-ideate

Arquivos sob teste: `eis-writer/skills/writer-ideate/SKILL.md`, `eis-writer/skills/writer-ideate/templates/brief.md`, `eis-writer/references/ideation-sources.md`, `eis-writer/skills/writer-setup/templates/sources.md`, e os trechos de `writer-create`, `writer-setup`, `pre-writing-discussion.md` e `data-root.md` que falam de ideação ou brief.

1. O frontmatter do SKILL.md tem `name: writer-ideate` (igual ao nome da pasta), `description` ≤ 1024 caracteres sem `<...>`, e `allowed-tools`.
2. A primeira ação da skill é localizar o `DATA_ROOT` por `data-root.md`, com o `BLOCKED` de lá.
3. Sem `ideation/sources.md`, a skill avisa, aponta o `/writer-setup` e segue só com o tema e as fontes avulsas; sem nenhum dos dois, para.
4. Fonte avulsa do pedido (PDF, Markdown, URL, pasta, texto colado) é lida inteira e sempre usada, e nunca é gravada em `sources.md`.
5. Fonte `use: on-request` só entra quando o pedido a nomeia; o `Never` repete a regra.
6. Fonte `use: published` só é lida por título e data, e serve para descartar ângulo já publicado.
7. Dois modos: explorar (sem tema nem fonte avulsa) devolve 3 a 5 temas; semeado (tema e/ou fonte avulsa) lê a semente primeiro e devolve 3 a 5 ângulos.
8. Ordenação: tema em mais de uma fonte primeiro, depois engajamento lido na fonte, depois o mais recente. Número de engajamento só quando lido na fonte.
9. Cada opção diz o tema, por que agora, as fontes com link ou path, e, pela busca de `personal-map.md` (`pmap-faq --lookup ... --type opinion`), sem ler os arquivos do personal map, se o autor é `a favor`, `contra`, `em parte` ou se a entrada `não cobre` a tese de cada fonte (ou `sem posição sua`), com a pergunta da entrada e um trecho curto da resposta; o veredito vem só do texto da entrada, e na dúvida é `não cobre`.
10. Nada é gravado em disco antes de o autor escolher uma opção.
11. Depois da escolha, a skill segue `pre-writing-discussion.md` e grava o brief de `templates/brief.md` em `ideation/briefs/<data>-<slug>.md`, sem sobrescrever (sufixo `-2`, `-3`).
12. O brief só leva como posição o que o autor disse ou aceitou na discussão; fontes com link ou path; número com o que mede e o período; lacunas em `Open gaps`.
13. A skill nunca escreve a peça nem dispara o `writer-create`; termina com o path do brief e o próximo passo `/writer-create --brief <path>`.
14. Privacidade: opções e briefs nunca levam nome de pessoa privada, de cliente ou dado que identifique alguém vindo de fonte local.
15. `ideation-sources.md` define o formato (um `##` por fonte; `type`, `where`, `read`, `use`), os tipos `feed`, `page`, `search`, `folder`, `file`, e que conteúdo em comentário do Obsidian (`%% ... %%`) é ignorado.
16. O template `sources.md` do setup não tem nenhuma fonte ativa (o exemplo está dentro de comentário do Obsidian, `%% ... %%`).
17. `writer-setup` cria `ideation/sources.md` do template no setup completo e quando falta num workspace existente, e o resumo tem a linha `Ideação`.
18. `writer-create` aceita `--brief`: tópico e canal do brief, `Author's position` como posição do pedido, `Outline` como ordem, só as `Sources` do brief citadas, nada de `Open gaps`; relê cada frase antes de salvar e corta o que não vem do brief.
19. `writer-create`, ao pedido de discutir antes ou sem tema, segue o `writer-ideate` (path relativo `../writer-ideate/SKILL.md`) e não gera até o autor pedir o texto.
20. `pre-writing-discussion.md` fecha com o brief salvo pelo `writer-ideate` e não manda gerar.
21. `data-root.md` e `maintainers/eis-writer/rules.md` mostram `ideation/sources.md` e `ideation/briefs/` no layout.
22. A skill abre os itens por trás de cada opção antes de mostrar, diz por opção o que foi lido (só título, parte pública) e fecha com uma lista de limites da leitura; "procure outros temas" é um conjunto novo, sem repetir opção, com aviso quando se apoia numa fonte só.
23. Descarta opção cujo ângulo já está nos publicados, em `drafts/` ou em `ideation/briefs/`; para peça que ensina, oferece primeiro as sementes do próprio autor.
24. Na rodada logo depois da escolha traz a fonte em tópicos, os dados com o que medem e a ressalva (número só de snippet marcado como não verificado), as posições registradas com `arquivo#heading` e objeções numeradas; posição registrada que parece contradizer a fonte é a objeção 1. Depois das respostas mostra a tese montada com as frases do autor, o outline e os pontos em aberto.
25. O brief: data lida do sistema na hora de gravar; `Thesis` diz que a peça é argumento do autor e que autor ou caso externo é apoio curto; `Author's position` com erros de ditado corrigidos; a resposta mostra o path absoluto, que é o único arquivo que `--brief` lê, o que ficou de fora e o próximo passo. O `Never` permite editar `sources.md` só quando o autor pede para adicionar fonte.
