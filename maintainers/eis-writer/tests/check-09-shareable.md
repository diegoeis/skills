# check-09 — Plugin compartilhável

Arquivos sob teste: tudo em `eis-writer/`, com atenção às references `dictated-blocks.md`, `argument-notes.md`, `short-messages.md`, `explanatory-pieces.md` e `article-diagrams.md`. Contra o princípio 12 do PRD e a regra "Nada de um autor específico dentro do plugin" em `maintainers/eis-writer/rules.md`.

## Itens

1. Nenhum arquivo cita nome de autor (a atribuição em `plugin.json` e `.claude-plugin/plugin.json` e o repositório público são a exceção), de pessoa, de cliente ou de empresa que não seja fonte pública citada como exemplo de formato.
2. Nenhum path de máquina ou de usuário (`/Users/`, `~/Documents`, `~/Sites`, caminhos de cofre de notas), nenhum token, e nenhuma credencial ou variável de ambiente de um serviço particular.
3. Nenhuma ferramenta, comando ou nome de skill que só existe num ambiente particular (agente de terceiros, publicador de um site, ferramenta de métricas da empresa de alguém). A skill diz "a ferramenta que a sessão tiver" quando precisa de uma.
4. Nenhuma regra de voz, estilo ou estrutura de um autor específico (lista de palavras que ele usa, estrutura de blog dele, tom dele). O que há de voz no plugin é genérico e cede às amostras e às correções do autor, como diz `prompt-assembly.md`.
5. Nenhuma suposição de idioma além do que o plugin já tem (exemplos em outro idioma são só exemplos; as instruções estão em inglês e a saída segue o idioma do usuário). Nenhuma dependência de Obsidian além do que o plugin já tinha.
6. Cada regra aparece em um lugar só: uma regra de `writer-create` não é repetida numa reference com texto diferente, e uma reference de pedido especial aponta `guardrails.md`, `corrections.md` e `personal-map.md` em vez de repeti-los.
7. O Step 1 do `writer-create` aponta cada uma das cinco references de pedidos especiais, e cada uma diz quando se aplica; as duas que pulam o pipeline (`dictated-blocks.md`, `argument-notes.md`) dizem que juízes e humanizer não rodaram.
8. `explanatory-pieces.md` e `short-messages.md` não mandam o modelo inventar posição, nem dar dado sem fonte, nem pôr descrição de estilo no prompt de geração.
