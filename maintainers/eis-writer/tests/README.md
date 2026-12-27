# Testes do eis-writer

Duas camadas, sem sobreposição:

- **Mecânico**: `maintainers/eis-writer/scripts/validate.sh` prova o que um script consegue (frontmatter, YAML, tamanho e `<`/`>` na description, campos permitidos, nome da skill = pasta, agentes somente-leitura, manifestos só com campos do schema e versões iguais, estrutura de pastas e arquivos, templates, paths relativos citados existem, sem path de máquina, sem `${CLAUDE_PLUGIN_ROOT}`, nome do autor só nos manifestos). Roda antes de qualquer entrega.
- **Invariantes**: `maintainers/eis-writer/tests/invariants.md` lista cerca de 20 propriedades que precisam continuar verdadeiras depois de qualquer reescrita das skills (contrato com o `eis-personal-map`, consentimento, disciplina de geração, contrato do workspace, fonte única, compartilhamento, desenho dos juízes, fronteiras entre skills). Cada uma diz onde verificar, por path. Não repetem o texto das skills nem do PRD: se uma regra pode ser reescrita sem quebrar ninguém, não é invariante.

## Como rodar as invariantes

Abra um agente novo (sub-agente `general-purpose` ou sessão separada) com este prompt:

```
Você é um juiz de invariantes. Não escreveu nenhum arquivo deste repositório.
Leia, nesta ordem:
1. maintainers/eis-writer/tests/invariants.md
2. Para cada invariante, os arquivos listados em "Onde verificar".

Para cada invariante, responda PASS ou FAIL. Em FAIL, cite o path e o trecho que
viola a propriedade. Em PASS, cite o path e o trecho que a sustenta. Julgue o
comportamento que as instruções produzem, não a redação. Não sugira correções.
Termine com um bloco `RESULTADO: N PASS / M FAIL`.
```

Rode depois de alterar um arquivo citado numa invariante e antes de entregar uma versão, depois do `validate.sh`.

## Regras

- Invariante é propriedade cuja violação quebra usuários ou outros plugins. Redação, datas, citações de papers e fatos mecânicos não entram.
- Invariante nova entra junto com a regra, nunca depois. Se um script consegue provar o item, ele vai para o `validate.sh`.
- Cada item tem uma linha e "Onde verificar" por path; sem citar o texto dos arquivos.

## Defeitos abertos

- `displayName` em `eis-writer/.claude-plugin/plugin.json` não está no schema oficial do manifesto Claude. O `validate.sh` só avisa, até o autor decidir.
- O passe do humanizer no `writer-create` contra o PRD (uma geração, sem reescrita em passes). A regra atual (`rules.md`, três edições limitadas, decisão do autor) e o PRD §3.5/3.6 ainda divergem.

## O que ainda não existe

Evals de comportamento: gerar texto a partir de fixtures de um autor fictício e julgar o resultado. Hoje só se prova que os documentos concordam e que as instruções existem, não que o plugin escreve bem. É o próximo passo.

## Histórico

- 2026-09: primeiros checks por bloco; teste real do setup troca orçamento configurável por 1000 palavras fixas; auditoria contra a documentação oficial (`userConfig.data_root`, `omitClaudeMd`).
- 2026-10: `writer-faq` entra e, em dezembro, sai junto com opiniões e mapa; canal vira texto livre.
- 2026-12: posições passam ao `eis-personal-map`; fingerprint do autor como gabarito do juiz; draft com o frontmatter da peça final; `writer-ideate` (0.13.0); references de pedidos especiais (0.14.0); `authorship.md` (0.15.0); fontes citadas por padrão, `facts-and-examples.md`, User rules e calibração só a pedido (0.16.0); frontmatter padrão do draft em `templates/draft.md`, com `excerpt` preenchido, e `frontmatter` do `config.json` como complemento (0.17.0).
- 2026-12-24: os 201 itens de 9 checks por bloco, que repetiam o PRD e as skills, foram trocados por `validate.sh` ampliado e por `invariants.md`.
