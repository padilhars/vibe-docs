#!/usr/bin/env bash
# check-file-size.sh — limite de tamanho de arquivo de código.
#
# Existe para economizar contexto do agente de IA: arquivo grande custa tokens
# a cada leitura e degrada a atenção do modelo. Entra no comando de verificação
# do projeto (TEST-STRATEGY.md), então a tarefa não termina com arquivo acima
# do teto.
#
# Uso:   scripts/check-file-size.sh [raiz=.]
# Config (variáveis de ambiente; os padrões são palpite, o valor real vem da
# seção 21 do Blueprint):
#   SIZE_WARN     alvo; acima disso só avisa            (padrão 300)
#   SIZE_MAX      teto; acima disso falha                (padrão 500)
#   SIZE_EXT      extensões verificadas, separadas por espaço
#   SIZE_EXCLUDE  nomes de pasta ignorados, separados por espaço
#
# Legado: .size-allowlist na raiz, uma linha por arquivo: "<caminho> <max_linhas>".
# Arquivo listado pode ficar acima do teto, mas não pode crescer além do número
# registrado (catraca). Ao dividir o arquivo, apague a linha.
#
# Saída: código 0 se nenhum arquivo passa do teto; 1 caso contrário.

set -u

ROOT="${1:-.}"
WARN="${SIZE_WARN:-300}"
MAX="${SIZE_MAX:-500}"
EXT="${SIZE_EXT:-ts tsx js jsx mjs py go rs java kt cs rb php vue svelte}"
EXCLUDE="${SIZE_EXCLUDE:-node_modules dist build .git vendor .venv venv coverage .next out target __pycache__ generated migrations}"
ALLOWLIST="$ROOT/.size-allowlist"

prune=()
for d in $EXCLUDE; do prune+=( -name "$d" -o ); done
names=()
for e in $EXT; do names+=( -name "*.$e" -o ); done
[ ${#prune[@]} -gt 0 ] && unset 'prune[${#prune[@]}-1]'
[ ${#names[@]} -gt 0 ] && unset 'names[${#names[@]}-1]'

allowed_max() {
  # Imprime o limite registrado para o arquivo ($1, relativo à raiz), ou nada.
  [ -f "$ALLOWLIST" ] || return 0
  awk -v f="$1" '$1 == f { print $2; exit }' "$ALLOWLIST"
}

fail=0
warns=()
fails=()

while IFS= read -r -d '' file; do
  rel="${file#"$ROOT"/}"
  lines=$(wc -l < "$file" | tr -d ' ')
  if [ "$lines" -gt "$MAX" ]; then
    cap=$(allowed_max "$rel")
    if [ -z "$cap" ]; then
      fails+=( "$rel: $lines linhas (teto $MAX)" )
      fail=1
    elif [ "$lines" -gt "$cap" ]; then
      fails+=( "$rel: $lines linhas, acima do registrado no .size-allowlist ($cap) — legado não pode crescer" )
      fail=1
    fi
  elif [ "$lines" -gt "$WARN" ]; then
    warns+=( "$rel: $lines linhas (alvo $WARN)" )
  fi
done < <(find "$ROOT" \( -type d \( "${prune[@]}" \) -prune \) -o \( -type f \( "${names[@]}" \) -print0 \))

if [ ${#warns[@]} -gt 0 ]; then
  echo "Acima do alvo de $WARN linhas:"
  printf '  - %s\n' "${warns[@]}"
fi
if [ ${#fails[@]} -gt 0 ]; then
  echo "ACIMA DO TETO — divida o arquivo em módulos menores antes de concluir a tarefa:"
  printf '  - %s\n' "${fails[@]}"
fi
[ "$fail" -eq 0 ] && [ ${#warns[@]} -eq 0 ] && echo "Tamanho de arquivo OK (alvo $WARN, teto $MAX)."
exit "$fail"
