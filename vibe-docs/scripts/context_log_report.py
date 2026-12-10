#!/usr/bin/env python3
"""
context_log_report.py — Resume o CONTEXT-LOG.md: quanto custa uma tarefa e onde.

O CONTEXT-LOG.md tem uma linha por tarefa concluída (ver
references/documents/context-log.md). Este script lê a tabela e mostra:
média e mediana de custo (quando preenchido pela pessoa), tarefas mais caras,
quantas compactaram, quantas foram refeitas e quantas leram muito fora do
`Contexto:`. É a base para decidir se um limite do kit precisa mudar.

Uso:
    python context_log_report.py <pasta-do-projeto>
"""
import re
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import CONTEXT_LOG, project_files, read  # noqa: E402

OUTSIDE_WARN = 5  # leituras fora do Contexto acima disso chamam atenção


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def number(text):
    m = re.search(r"\d+(?:[.,]\d+)?", text.replace("$", "").replace("k", "000"))
    return float(m.group(0).replace(",", ".")) if m else None


def yes(text):
    return text.strip().lower() in {"sim", "s", "yes", "y", "x", "✔", "✅"}


def main():
    if len(sys.argv) != 2:
        print("Uso: python context_log_report.py <pasta-do-projeto>")
        sys.exit(1)
    files = project_files(Path(sys.argv[1]))
    if CONTEXT_LOG not in files:
        print(f"❌ {CONTEXT_LOG} não encontrado.")
        sys.exit(1)

    header, rows = None, []
    for line in read(files[CONTEXT_LOG]).splitlines():
        if not line.strip().startswith("|"):
            continue
        c = cells(line)
        if header is None:
            if c and c[0].lower().startswith("tarefa"):
                header = [h.lower() for h in c]
            continue
        if set("".join(c)) <= set("-: "):
            continue
        if len(c) >= len(header) and re.match(r"^TASK-\d+", c[0]):
            rows.append(dict(zip(header, c)))

    if not rows:
        print("Nenhuma tarefa registrada ainda.")
        sys.exit(0)

    def col(prefix):
        return next((h for h in header if h.startswith(prefix)), None)

    k_cost, k_comp, k_ref, k_read = col("custo"), col("compactou"), col("refeito"), col("leituras")
    print(f"Tarefas registradas: {len(rows)}")

    costs = [(r["tarefa"], number(r[k_cost])) for r in rows if k_cost and number(r.get(k_cost, "")) is not None]
    if costs:
        vals = [v for _, v in costs]
        print(f"Custo ({len(costs)} tarefa(s) com valor): média {statistics.mean(vals):.2f}, mediana {statistics.median(vals):.2f}, máx {max(vals):.2f}")
        print("Mais caras:", ", ".join(f"{t} ({v:g})" for t, v in sorted(costs, key=lambda x: -x[1])[:3]))
    else:
        print("Custo: ainda sem valores — preencha a coluna com o que o /usage mostrou ao fim da tarefa.")

    if k_comp:
        n = sum(yes(r[k_comp]) for r in rows)
        print(f"Compactaram: {n} de {len(rows)}" + ("  ← tarefas grandes demais ou Contexto inchado" if n > len(rows) / 4 else ""))
    if k_ref:
        n = sum(yes(r[k_ref]) for r in rows)
        print(f"Refeitas: {n} de {len(rows)}" + ("  ← economia que custa qualidade: rever Modo/plano" if n > len(rows) / 5 else ""))
    if k_read:
        heavy = []
        for r in rows:
            m = re.search(r"\((\d+)\s*fora", r[k_read])
            if m and int(m.group(1)) > OUTSIDE_WARN:
                heavy.append(f"{r['tarefa']} ({m.group(1)})")
        if heavy:
            print(f"Leram muito fora do Contexto: {', '.join(heavy)} → reescreva o `Contexto:` dessas tarefas")


if __name__ == "__main__":
    main()
