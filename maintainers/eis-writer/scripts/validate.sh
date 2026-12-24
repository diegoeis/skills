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

if (( FAIL == 0 )); then
  echo "OK"
else
  echo "Validação falhou." >&2
  exit 1
fi
