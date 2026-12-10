#!/bin/bash
# filter-test-output.sh — hook PreToolUse (matcher "Bash") que reescreve o comando
# de teste para devolver só as últimas linhas da saída. OPCIONAL: depende de `jq`.
#
# Antes de ligar:
#  1. Troque o padrão abaixo pelo(s) comando(s) reais de teste do projeto
#     (TEST-STRATEGY.md). Padrão errado = hook que nunca age.
#  2. Confira na documentação atual de hooks do Claude Code o formato da
#     configuração e a variável do diretório do projeto: eles mudam.
#  3. Confirme com `/hooks` que ele aparece e teste com um comando de verdade.
#
# Modelo adaptado do exemplo da documentação "Manage costs effectively".
input=$(cat)
cmd=$(echo "$input" | jq -r '.tool_input.command')

pattern='^(npm test|npm run test|pytest|go test)( [^;&|<>`$#\\[:cntrl:]]*)?$'
if [[ "$cmd" =~ $pattern ]]; then
  filtered_cmd="$cmd 2>&1 | tail -n 100"
  echo "$input" | jq --arg filtered "$filtered_cmd" \
    '{hookSpecificOutput: {hookEventName: "PreToolUse", updatedInput: (.tool_input + {command: $filtered})}}'
else
  echo "{}"
fi
