#!/usr/bin/env python3
"""
build_handoff_pack.py — Monta o repositório no layout final do handoff.

Durante a documentação tudo vive numa pasta só. No handoff, o Claude Code
precisa de:

    <repositório>/
    ├── CLAUDE.md             ← raiz: é onde o Claude Code o carrega
    ├── .claude/              ← settings.json, rules/, agents/
    ├── scripts/              ← check-file-size.sh (e o que o kit trouxer)
    └── docs/                 ← todos os outros documentos

Este script copia a pasta do projeto para esse layout numa pasta de saída
(nunca altera a pasta de origem) e, com --zip, gera o arquivo compactado que o
usuário extrai na raiz do repositório. Não instala nada e não toca em
repositório existente: a saída é uma pasta nova.

Antes de montar, roda o handoff_check.py; com bloqueio, não monta (use --force
para montar mesmo assim, avisando o usuário do que falta).

Uso:
    python build_handoff_pack.py <pasta-do-projeto> <pasta-de-saída> [--zip] [--force]
"""

import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _common import CLAUDE_MD, NOT_PROJECT_DOCS  # noqa: E402

HERE = Path(__file__).resolve().parent


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    flags = {a for a in sys.argv[1:] if a.startswith("--")}
    if len(args) != 2 or not flags <= {"--zip", "--force"}:
        print(__doc__)
        sys.exit(1)

    src, out = Path(args[0]), Path(args[1])
    if not src.is_dir():
        print(f"❌ Pasta de projeto não encontrada: {src}")
        sys.exit(1)
    if out.exists() and any(out.iterdir()):
        print(f"❌ {out} já existe e não está vazia — escolha uma pasta nova.")
        sys.exit(1)

    check = subprocess.run([sys.executable, "-I", str(HERE / "handoff_check.py"), str(src)])
    if check.returncode != 0 and "--force" not in flags:
        print("\n❌ O handoff_check apontou bloqueios. Resolva-os ou use --force para montar mesmo assim.")
        sys.exit(1)

    out.mkdir(parents=True, exist_ok=True)
    docs = out / "docs"
    docs.mkdir()

    moved = {"raiz": [], "docs": [], "kit": []}
    for item in sorted(src.iterdir()):
        if item.name in (".git", "__pycache__"):
            continue
        if item.is_file() and item.name == CLAUDE_MD:
            shutil.copy2(item, out / item.name)
            moved["raiz"].append(item.name)
        elif item.is_file() and item.suffix == ".md" and item.name not in NOT_PROJECT_DOCS:
            shutil.copy2(item, docs / item.name)
            moved["docs"].append(item.name)
        elif item.is_dir() and item.name in (".claude", "scripts"):
            shutil.copytree(item, out / item.name)
            moved["kit"].append(item.name + "/")
        elif item.is_file() and item.name == ".size-allowlist":
            shutil.copy2(item, out / item.name)
            moved["kit"].append(item.name)
        else:
            print(f"ℹ️  Ignorado (não faz parte do pacote): {item.name}")

    # Relatórios da skill que rodam no repositório (só biblioteca padrão; precisam de python3).
    tools = out / "scripts" / "vibe-docs"
    tools.mkdir(parents=True, exist_ok=True)
    for name in ("_common.py", "context_budget.py", "context_log_report.py"):
        shutil.copy2(HERE / name, tools / name)
    moved["kit"].append("scripts/vibe-docs/")

    for script in (out / "scripts").glob("*.sh") if (out / "scripts").is_dir() else []:
        script.chmod(script.stat().st_mode | 0o111)

    print(f"\n📦 Pacote montado em {out}")
    print(f"  raiz : {', '.join(moved['raiz']) or '—'}")
    print(f"  docs/: {len(moved['docs'])} documento(s)")
    print(f"  kit  : {', '.join(moved['kit']) or '—'}")

    if "--zip" in flags:
        archive = shutil.make_archive(str(out), "zip", root_dir=out)
        print(f"  zip  : {archive}")

    print("\nPróximo passo (do usuário): extrair na RAIZ do repositório de código, abrir o Claude Code ali "
          "e conferir com /context que só o CLAUDE.md, STATE.md e LEARNINGS.md foram carregados.")


if __name__ == "__main__":
    main()
