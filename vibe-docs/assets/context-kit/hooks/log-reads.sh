#!/bin/bash
# log-reads.sh — hook PostToolUse (matcher "Read"), assíncrono. OPCIONAL.
# Registra cada arquivo que o agente leu em .claude/logs/reads.log, para o
# scripts/vibe-docs/reads_report.py comparar com o campo `Contexto:` da tarefa.
#
# Depende de `jq`. Antes de confiar nele: leia um arquivo numa sessão e confira
# que apareceu uma linha no log. Se o campo do caminho tiver outro nome na sua
# versão do Claude Code, ajuste a linha do jq. Ligue com o trecho de
# assets/context-kit/settings.reads-log.json e ponha `.claude/logs/` no .gitignore.
input=$(cat)
path=$(echo "$input" | jq -r '.tool_input.file_path // .tool_input.path // empty')
[ -z "$path" ] && exit 0
dir="${CLAUDE_PROJECT_DIR:-.}/.claude/logs"
mkdir -p "$dir"
printf '%s\t%s\n' "$(date +%s)" "$path" >> "$dir/reads.log"
exit 0
