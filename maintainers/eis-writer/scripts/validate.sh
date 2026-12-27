#!/usr/bin/env bash
#
# validate.sh — Checagens estáticas do plugin eis-writer
#
# Verifica o que o validador de instalação de plugins rejeita:
#  - todo SKILL.md e agents/*.md com frontmatter e campos name/description
#  - frontmatter que carrega num parser YAML estrito (valor com ': ' vai entre aspas)
#  - description com no máximo 1024 caracteres e sem '<...>'
# E o que as regras do projeto exigem:
#  - nenhum {{placeholder}} fora de templates/
#  - nenhuma menção a ${CLAUDE_PLUGIN_DATA} ou ~/.claude/ como lugar de estado
#  - nenhum ${CLAUDE_PLUGIN_ROOT} (paths relativos à pasta da skill: roda em qualquer host)
#  - nenhum path de máquina ou de usuário (/Users/, ~/Documents, ~/Sites)
#  - plugin.json (Agent Plugins) e .claude-plugin/plugin.json com a mesma versão
#  - estrutura (pastas e arquivos esperados), campos do frontmatter de skills e agentes,
#    nome da skill = pasta, agentes somente-leitura, manifestos só com campos do schema,
#    templates, paths relativos citados existem, nome do autor só nos manifestos
#  - `displayName` no manifesto Claude é só aviso (decisão do autor pendente)
#
# Uso, a partir de qualquer pasta: bash maintainers/eis-writer/scripts/validate.sh
# Saída 0 = ok; 1 = falhou (motivos no stderr)

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
# maintainers/eis-writer/scripts -> raiz do repositório (3 níveis acima)
REPO_ROOT="$(cd "$SCRIPT_DIR/../../.." && pwd)"
PLUGIN_DIR="$REPO_ROOT/eis-writer"

cd "$PLUGIN_DIR"
FAIL=0

for f in skills/*/SKILL.md agents/*.md; do
  [[ -f "$f" ]] || continue
  if [[ "$(head -1 "$f")" != "---" ]]; then
    echo "Erro: $f sem frontmatter na primeira linha" >&2; FAIL=1; continue
  fi
  for field in name description; do
    grep -q "^${field}:" "$f" || { echo "Erro: $f sem campo '$field'" >&2; FAIL=1; }
  done
  DESC_LEN=$(grep -m1 '^description:' "$f" | sed 's/^description:[[:space:]]*//' | tr -d '\n' | wc -c | tr -d ' ')
  if (( DESC_LEN > 1024 )); then
    echo "Erro: $f description com $DESC_LEN caracteres (max 1024)" >&2; FAIL=1
  fi
  if grep -m1 '^description:' "$f" | grep -q '<[^>]*>'; then
    echo "Erro: $f description contem '<...>' (o validador le como tag XML)" >&2; FAIL=1
  fi
  printf "%4d  %s\n" "$DESC_LEN" "$f"
done

# {{placeholder}} real (chave fechando com }} e sem crase antes) fora de templates/
if grep -rEn '[^`]\{\{[A-Z_]+\}\}' --include='*.md' --include='*.json' . | grep -v '/templates/' ; then
  echo "Erro: placeholder fora de templates/ (acima)" >&2; FAIL=1
fi

# Estado nunca em CLAUDE_PLUGIN_DATA ou ~/.claude — só permitido em frase que nega,
# explica por que não, ou descreve onde o Claude Code (não o plugin) grava userConfig.
if grep -rn 'CLAUDE_PLUGIN_DATA\|~/.claude/' --include='*.md' . | grep -viE 'not reachable|unreachable|no lookup|nothing under|nothing in|never|não|why not|meant for|pluginConfigs' ; then
  echo "Erro: menção a CLAUDE_PLUGIN_DATA ou ~/.claude/ que não é negação nem explicação (acima)" >&2; FAIL=1
fi

if grep -rn 'CLAUDE_PLUGIN_ROOT' --include='*.md' --include='*.json' . ; then
  echo "Erro: \${CLAUDE_PLUGIN_ROOT} em eis-writer/ (use path relativo à pasta da skill)" >&2; FAIL=1
fi

# Frontmatter em YAML estrito (um description com ': ' sem aspas quebra parsers estritos)
if python3 -c 'import yaml' 2>/dev/null; then
  if ! python3 - <<'PY'
import glob, sys, yaml
bad = 0
for f in sorted(glob.glob("skills/*/SKILL.md") + glob.glob("agents/*.md")):
    text = open(f, encoding="utf-8").read()
    parts = text.split("---", 2)
    try:
        meta = yaml.safe_load(parts[1])
        assert isinstance(meta, dict) and meta.get("name") and meta.get("description")
    except Exception as e:
        print(f"Erro: {f} com frontmatter YAML inválido ({e.__class__.__name__})", file=sys.stderr)
        bad = 1
sys.exit(bad)
PY
  then FAIL=1; fi
else
  echo "Aviso: PyYAML ausente, checagem de YAML estrito pulada" >&2
fi

# Paths de máquina ou de usuário não entram no plugin (ele é compartilhável)
if grep -rnE '/Users/|~/Documents|~/Sites|/home/[a-z]' --include='*.md' --include='*.json' . ; then
  echo "Erro: path de máquina ou de usuário em eis-writer/ (acima)" >&2; FAIL=1
fi

V_CLAUDE=$(python3 -c 'import json;print(json.load(open(".claude-plugin/plugin.json"))["version"])')
V_AGENT=$(python3 -c 'import json;print(json.load(open("plugin.json"))["version"])' 2>/dev/null || echo ausente)
if [[ "$V_CLAUDE" != "$V_AGENT" ]]; then
  echo "Erro: versões diferentes — .claude-plugin/plugin.json $V_CLAUDE, plugin.json $V_AGENT" >&2; FAIL=1
fi

# Estrutura, manifestos, agentes, templates e paths referenciados (o que um script prova)
if ! python3 - <<'PY'
import glob, json, os, re, sys

err, warn = [], []
E = err.append
W = warn.append

# --- estrutura: o que precisa existir
for d in ["skills/writer-setup", "skills/writer-create", "skills/writer-ideate", "skills/writer-calibrate", "agents", "references"]:
    if not os.path.isdir(d): E(f"pasta ausente: {d}")
for f in ["README.md", "plugin.json", ".claude-plugin/plugin.json",
          "agents/style-judge.md", "agents/opinion-judge.md", "agents/correction-writer.md",
          "references/data-root.md", "references/prompt-assembly.md", "references/eval-report.md",
          "references/channel-limits.md", "references/personal-map.md", "references/authorship.md", "references/facts-and-examples.md",
          "references/pre-writing-discussion.md", "references/ideation-sources.md",
          "skills/writer-calibrate/references/fingerprint.md",
          "skills/writer-ideate/templates/brief.md", "skills/writer-create/templates/draft.md",
          "skills/writer-setup/templates/config.json", "skills/writer-setup/templates/guardrails.md",
          "skills/writer-setup/templates/corrections.md", "skills/writer-setup/templates/voice-fingerprint.md",
          "skills/writer-setup/templates/sources.md", "skills/writer-setup/templates/agents-template.md",
          "skills/writer-setup/templates/claude-template.md"]:
    if not os.path.isfile(f): E(f"arquivo ausente: {f}")
if os.path.exists("voice") or os.path.exists("drafts"):
    E("estado de usuário dentro da pasta do plugin (voice/ ou drafts/)")
for f in glob.glob("**/*", recursive=True):
    if re.search(r"pack\.sh|\.zip$", f): E(f"empacotamento no plugin: {f}")

# --- SKILL.md: campos do spec Agent Skills, nome = pasta, prefixo writer-
SKILL_FIELDS = {"name", "description", "allowed-tools", "license", "compatibility", "metadata"}
def front(path):
    parts = open(path, encoding="utf-8").read().split("---", 2)
    keys = [m.group(1) for m in re.finditer(r"^([A-Za-z][\w-]*):", parts[1], re.M)]
    return parts[1], keys
for f in sorted(glob.glob("skills/*/SKILL.md")):
    fm, keys = front(f)
    folder = os.path.basename(os.path.dirname(f))
    extra = set(keys) - SKILL_FIELDS
    if extra: E(f"{f}: campos fora do spec Agent Skills: {sorted(extra)}")
    m = re.search(r"^name:\s*(\S+)", fm, re.M)
    if not m or m.group(1) != folder: E(f"{f}: name diferente do nome da pasta")
    if not re.fullmatch(r"writer-[a-z0-9]+(-[a-z0-9]+)*", folder) or len(folder) > 64:
        E(f"{f}: nome de skill fora de kebab-case com prefixo writer- (max 64)")

# --- agentes: somente-leitura, sem 'tools', juízes com omitClaudeMd
for f in sorted(glob.glob("agents/*.md")):
    fm, keys = front(f)
    if "tools" in keys: E(f"{f}: lista 'tools' (deve herdar da sessão e restringir por disallowedTools)")
    m = re.search(r"^disallowedTools:\s*(.+)$", fm, re.M)
    denied = {x.strip() for x in m.group(1).split(",")} if m else set()
    for t in ["Write", "Edit", "Bash", "Agent"]:
        if t not in denied: E(f"{f}: disallowedTools sem {t}")
    if f.endswith(("style-judge.md", "opinion-judge.md")) and not re.search(r"^omitClaudeMd:\s*true\s*$", fm, re.M):
        E(f"{f}: juiz sem omitClaudeMd: true")

# --- manifestos
CLAUDE_FIELDS = {"$schema", "name", "version", "description", "author", "homepage", "repository", "license",
                 "keywords", "skills", "commands", "agents", "hooks", "mcpServers", "outputStyles",
                 "lspServers", "userConfig", "channels", "dependencies", "monitors"}
AGENT_FIELDS = {"$schema", "name", "version", "description", "author", "license", "keywords", "repository", "homepage"}
cm = json.load(open(".claude-plugin/plugin.json", encoding="utf-8"))
am = json.load(open("plugin.json", encoding="utf-8"))
for label, m, fields in [(".claude-plugin/plugin.json", cm, CLAUDE_FIELDS), ("plugin.json", am, AGENT_FIELDS)]:
    if m.get("name") != "eis-writer": E(f"{label}: name diferente de eis-writer")
    if not re.fullmatch(r"\d+\.\d+\.\d+", str(m.get("version", ""))): E(f"{label}: version fora de semver")
    if not isinstance(m.get("author"), dict) or not m["author"].get("name"): E(f"{label}: sem author.name")
    if re.search(r"[<>]", m.get("description", "")): E(f"{label}: description com '<' ou '>'")
    for k in sorted(set(m) - fields):
        if k == "displayName":
            W(f"{label}: 'displayName' não está no schema oficial do manifesto Claude (defeito aberto, decisão do autor pendente)")
        else:
            E(f"{label}: campo fora do schema: {k}")
dr = cm.get("userConfig", {}).get("data_root", {})
if dr.get("type") != "directory" or not dr.get("title") or not dr.get("description"):
    E(".claude-plugin/plugin.json: userConfig.data_root precisa de type=directory, title e description")

# --- templates
tc = json.load(open("skills/writer-setup/templates/config.json", encoding="utf-8"))
if tc.get("plugin") != "eis-writer" or "judgeModel" not in tc: E("template config.json sem plugin/judgeModel")
if "wordBudget" in json.dumps(tc): E("template config.json com wordBudget (orçamento é constante, não config)")
if len(open("skills/writer-setup/templates/agents-template.md", encoding="utf-8").read().split()) > 200:
    E("agents-template.md com mais de 200 palavras")
ct = open("skills/writer-setup/templates/claude-template.md", encoding="utf-8").read()
if "@AGENTS.md" not in ct or len(ct.strip().splitlines()) > 3: E("claude-template.md deve ser só título + @AGENTS.md")
if "wordBudget" in "".join(open(f, encoding="utf-8").read() for f in glob.glob("**/*.md", recursive=True)):
    E("menção a wordBudget no plugin")

# --- paths relativos citados em SKILL.md, references, agents e templates existem
pat = re.compile(r"(?<![\w./-])((?:\.\./)+[A-Za-z0-9_./-]+\.(?:md|json)|(?:references|templates)/[A-Za-z0-9_./-]+\.(?:md|json))")
for f in sorted(glob.glob("**/*.md", recursive=True)):
    if f == "README.md": continue
    here = os.path.dirname(f)
    skill_root = os.path.join(*f.split("/")[:2]) if f.startswith("skills/") else here
    for m in pat.finditer(open(f, encoding="utf-8").read()):
        rel = m.group(1)
        if not any(os.path.exists(os.path.normpath(os.path.join(base, rel))) for base in (here, skill_root, ".")):
            E(f"{f}: path citado não existe: {rel}")

# --- nomes próprios: só a atribuição nos manifestos
for f in glob.glob("**/*", recursive=True):
    if os.path.isfile(f) and f.endswith((".md", ".json", ".sh")) and f not in ("plugin.json", ".claude-plugin/plugin.json"):
        if re.search(r"Diego|diegoeis", open(f, encoding="utf-8").read()): E(f"{f}: nome do autor fora dos manifestos")

for w in warn: print(f"Aviso: {w}", file=sys.stderr)
for e in err: print(f"Erro: {e}", file=sys.stderr)
sys.exit(1 if err else 0)
PY
then FAIL=1; fi

if (( FAIL == 0 )); then
  echo "OK"
else
  echo "Validação falhou." >&2
  exit 1
fi
