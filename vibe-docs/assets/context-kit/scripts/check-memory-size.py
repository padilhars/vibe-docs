#!/usr/bin/env python3
"""
check-memory-size.py — teto de tamanho do STATE.md e do LEARNINGS.md.

Os dois arquivos são importados com @ pelo CLAUDE.md, ou seja, carregados
inteiros em TODA sessão do Claude Code. Sem teto, eles crescem a cada tarefa
(o agente acrescenta e ninguém poda) até custarem dezenas de milhares de tokens
antes da primeira pergunta. Este script transforma o limite, que antes era só
uma instrução, numa verificação que o agente não consegue ignorar.

Três modos:

  check-memory-size.py [pasta-docs]
      Verificação. Entra no comando de verificação do projeto e no CI.
      Sai com 1 se algum dos dois passar do teto.

  check-memory-size.py --hook post
      Hook PostToolUse (matcher Write|Edit). Lê a entrada do hook em stdin; se o
      arquivo editado for o STATE.md ou o LEARNINGS.md e estiver acima do teto,
      sai com 2: o Claude Code devolve a mensagem ao agente, que poda na hora.

  check-memory-size.py --hook stop
      Hook Stop. Sai com 2 (o agente não encerra) se algum dos dois estiver
      acima do teto. Respeita stop_hook_active para não entrar em laço: na
      segunda tentativa de encerrar, deixa passar.

Config (variáveis de ambiente):
  MEMORY_DOCS_DIR          pasta dos dois arquivos, relativa à raiz  (padrão docs)
  STATE_MAX_BYTES          teto do STATE.md                          (padrão 3072)
  LEARNINGS_MAX_BYTES      teto do LEARNINGS.md                      (padrão 6144)
  LEARNINGS_ITEM_MAX_CHARS item longo, citado na mensagem            (padrão 200)

A raiz do projeto é $CLAUDE_PROJECT_DIR, ou a pasta atual.
Os padrões repetem os de scripts/vibe-docs/_common.py (MEMORY_MAX_BYTES).

Só biblioteca padrão; Python 3.8+.
"""

import json
import os
import sys
from pathlib import Path

LIMITS = {
    "STATE.md": int(os.environ.get("STATE_MAX_BYTES", "3072")),
    "LEARNINGS.md": int(os.environ.get("LEARNINGS_MAX_BYTES", "6144")),
}
ITEM_MAX = int(os.environ.get("LEARNINGS_ITEM_MAX_CHARS", "200"))
ARCHIVE = {"STATE.md": "STATE-HISTORICO.md", "LEARNINGS.md": "LEARNINGS-ARQUIVO.md"}


def root_dir() -> Path:
    return Path(os.environ.get("CLAUDE_PROJECT_DIR") or ".").resolve()


def docs_dir(arg=None) -> Path:
    if arg:
        return Path(arg).resolve()
    root = root_dir()
    docs = root / os.environ.get("MEMORY_DOCS_DIR", "docs")
    # Durante a documentação tudo fica numa pasta só, sem docs/.
    if not (docs / "STATE.md").exists() and (root / "STATE.md").exists():
        return root
    return docs


def kb(n: int) -> str:
    return f"{n / 1024:.1f} KB"


def long_lines(path: Path, limit: int):
    out = []
    for i, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        if len(line) > limit and not line.lstrip().startswith(("<!--", "-->")):
            out.append((i, len(line)))
    return sorted(out, key=lambda x: -x[1])[:5]


def how_to_fix(name: str, path: Path, size: int) -> str:
    limit = LIMITS[name]
    archive = f"{path.parent.name}/archive/{ARCHIVE[name]}" if path.parent.name else f"archive/{ARCHIVE[name]}"
    head = (
        f"{path.parent.name}/{name} tem {kb(size)}, acima do teto de {kb(limit)}. "
        "Ele é carregado inteiro em toda sessão, então cada KB a mais custa em todas elas.\n"
        "Reduza o arquivo agora, antes de seguir. MOVA, não apague: mover para o arquivo morto não precisa de aprovação. "
        "Leve o texto como está — o arquivo morto não tem teto; resumir é só para o que fica.\n"
    )
    if name == "STATE.md":
        body = (
            f"1. Leve o histórico (sessões anteriores, tarefas concluídas além das 5 últimas, narrativa) para o FIM de {archive}, "
            "uma entrada curta por tarefa.\n"
            "2. Deixe só: Em andamento · Concluídas recentemente (máx. 5, uma linha cada) · Próximas · Bloqueios · Questões em aberto.\n"
            "3. O relato do que foi feito vai na mensagem de commit, nunca no STATE.md."
        )
    else:
        body = (
            "1. Item que vale só para um módulo: para .claude/rules/<módulo>.md, seção \"Aprendizados\".\n"
            f"2. Item que não precisa estar em toda sessão (caso raro, detalhe de uma tarefa, contexto histórico): para o FIM de {archive}.\n"
            f"3. Junte itens repetidos e deixe cada um numa linha de até {ITEM_MAX} caracteres; o detalhe fica no arquivo morto."
        )
        longs = long_lines(path, ITEM_MAX)
        if longs:
            body += "\nLinhas mais longas: " + ", ".join(f"linha {i} ({n} caracteres)" for i, n in longs) + "."
    return head + body


def over_limit(folder: Path):
    found = []
    for name, limit in LIMITS.items():
        p = folder / name
        if p.exists():
            size = p.stat().st_size
            if size > limit:
                found.append((name, p, size))
    return found


def read_hook_input() -> dict:
    try:
        return json.loads(sys.stdin.read() or "{}")
    except json.JSONDecodeError:
        return {}


def hook_post() -> int:
    data = read_hook_input()
    file_path = (data.get("tool_input") or {}).get("file_path") or ""
    if not file_path:
        return 0
    p = Path(file_path)
    if p.name not in LIMITS or p.parent.name == "archive" or not p.exists():
        return 0
    size = p.stat().st_size
    if size <= LIMITS[p.name]:
        return 0
    print(how_to_fix(p.name, p, size), file=sys.stderr)
    return 2


def hook_stop() -> int:
    data = read_hook_input()
    if data.get("stop_hook_active"):
        return 0
    found = over_limit(docs_dir())
    if not found:
        return 0
    print("\n\n".join(how_to_fix(n, p, s) for n, p, s in found), file=sys.stderr)
    return 2


def check(arg=None) -> int:
    folder = docs_dir(arg)
    found = over_limit(folder)
    for name, limit in LIMITS.items():
        p = folder / name
        if p.exists() and (name, p, p.stat().st_size) not in found:
            print(f"{name}: {kb(p.stat().st_size)} (teto {kb(limit)}) — OK")
    if not found:
        return 0
    for n, p, s in found:
        print("ACIMA DO TETO — " + how_to_fix(n, p, s) + "\n")
    return 1


def main() -> int:
    args = sys.argv[1:]
    if args[:1] == ["--hook"]:
        mode = args[1] if len(args) > 1 else ""
        if mode == "post":
            return hook_post()
        if mode == "stop":
            return hook_stop()
        print("Uso: check-memory-size.py --hook post|stop", file=sys.stderr)
        return 0  # hook mal configurado não deve travar a sessão
    if args and args[0].startswith("-"):
        print(__doc__)
        return 1
    return check(args[0] if args else None)


if __name__ == "__main__":
    sys.exit(main())
