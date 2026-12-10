#!/usr/bin/env python3
"""
reads_report.py — Compara o que o agente leu com o `Contexto:` da tarefa.

Lê o log do hook log-reads.sh (.claude/logs/reads.log), acha a tarefa no
BACKLOG.md e lista as leituras que não casam com nada do campo `Contexto:`.
Leitura fora do contexto não é erro: é sinal de que a tarefa foi escrita sem
o que precisava (corrija o backlog) ou de que o agente explorou à toa.

Uso (da raiz do repositório):
    python scripts/vibe-docs/reads_report.py TASK-012 [--reset]

--reset esvazia o log depois do relatório (use ao fim da tarefa, para a
próxima começar limpa). Só biblioteca padrão; precisa de python3.
"""
import re
import sys
from pathlib import Path

ALWAYS_OK = {"CLAUDE.md", "STATE.md", "LEARNINGS.md", "CONTEXT-MAP.md", "BACKLOG.md", "CONTEXT-LOG.md"}


def find_backlog(root: Path):
    for cand in (root / "docs" / "BACKLOG.md", root / "BACKLOG.md"):
        if cand.exists():
            return cand
    return None


def task_context(backlog: Path, task: str) -> str:
    block, inside = [], False
    for line in backlog.read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.match(r"^\s*-\s*\[[ xX]\]\s*\*\*(TASK-\d+)\*\*", line)
        if m:
            if inside:
                break
            inside = m.group(1) == task
        if inside:
            block.append(line)
    for line in block:
        m = re.match(r"^\s+-\s*Contexto\s*:\s*(.*)$", line)
        if m:
            return m.group(1)
    return ""


def tokens_of(context: str):
    toks = set()
    for t in re.findall(r"[A-Za-z0-9_./*-]+", context):
        t = t.strip("./").strip("*")
        if len(t) > 2 and ("/" in t or "." in t):
            toks.add(t)
    return toks


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1 or not re.match(r"^TASK-\d+$", args[0]):
        print(__doc__)
        sys.exit(1)
    task, root = args[0], Path.cwd()
    log = root / ".claude" / "logs" / "reads.log"
    if not log.exists():
        print("Sem log de leituras (.claude/logs/reads.log): o hook log-reads.sh não está ligado ou nada foi lido.")
        sys.exit(0)

    backlog = find_backlog(root)
    if backlog is None:
        print("BACKLOG.md não encontrado em docs/ nem na raiz.")
        sys.exit(1)
    context = task_context(backlog, task)
    if not context:
        print(f"{task}: sem campo 'Contexto:' no backlog — toda leitura conta como fora do contexto.")
    toks = tokens_of(context)

    reads = []
    for line in log.read_text(encoding="utf-8", errors="replace").splitlines():
        parts = line.split("\t", 1)
        if len(parts) == 2:
            reads.append(parts[1].strip())
    unique = list(dict.fromkeys(reads))
    outside = []
    for r in unique:
        name = Path(r).name
        if name in ALWAYS_OK:
            continue
        if any(t in r or Path(t).name == name for t in toks):
            continue
        outside.append(r)

    print(f"{task}: {len(reads)} leitura(s), {len(unique)} arquivo(s) distinto(s), {len(outside)} fora do Contexto.")
    for r in outside[:15]:
        print(f"  - {r}")
    if len(outside) > 15:
        print(f"  ... e mais {len(outside) - 15}")
    print(f"\nPara o CONTEXT-LOG.md: leituras {len(unique)} ({len(outside)} fora do Contexto)")
    if "--reset" in sys.argv:
        log.write_text("", encoding="utf-8")
        print("Log esvaziado.")


if __name__ == "__main__":
    main()
