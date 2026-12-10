#!/usr/bin/env python3
"""
context_budget.py — Quanto contexto o projeto gasta, e onde.

Mede o que o Claude Code carrega no início de toda sessão (CLAUDE.md, arquivos
importados com @, regras sem `paths`), o tamanho dos documentos que ficam sob
demanda, e confere o kit de contexto: CONTEXT-MAP.md, .claude/settings.json,
.claude/rules/ e .claude/agents/.

Os números de tokens são uma estimativa grosseira (caracteres / 4), boa para
comparar arquivos entre si, não para faturar. Os limites são heurísticas
declaradas nas constantes abaixo; ajuste-as aqui, não de cabeça.

Uso:
    python context_budget.py <pasta-do-projeto>

Saída: código 0 sem bloqueio, 1 se houver bloqueio. Também é chamado pelo
handoff_check.py.
"""

import json
import re
import sys
from pathlib import Path

# Garante o import de _common mesmo em modo isolado (python -I).
sys.path.insert(0, str(Path(__file__).resolve().parent))

from _common import (  # noqa: E402
    ARCHIVE_DIR,
    ARCHIVE_FILES,
    CLAUDE_MD,
    CONTEXT_LOG,
    CONTEXT_MAP,
    MEMORY_HOOK_SCRIPT,
    MEMORY_MAX_BYTES,
    PROJECT_FILENAME,
    locate_kit_root,
    project_files,
    read,
    split_frontmatter,
)

CHARS_PER_TOKEN = 4
CLAUDE_MAX_LINES = 200          # recomendação da documentação do Claude Code
ALWAYS_LOADED_WARN_TOKENS = 6000  # heurística: CLAUDE.md + STATE + LEARNINGS + regras sem paths
LEARNINGS_ITEM_MAX_CHARS = 200  # um aprendizado por linha, curto; detalhe vai para o arquivo morto
DOC_SPLIT_LINES = 400           # acima disso, considere dividir por módulo
CONTEXT_MAP_MAX_LINES = 150
RULE_MAX_LINES = 60
CONTEXT_LOG_MAX_LINES = 200
SKILL_MAX_COUNT = 5             # cada descrição entra no contexto em todo turno
SKILL_MAX_LINES = 150           # documentação recomenda < 500; aqui o alvo é bem menor
SKILL_DESC_WARN_CHARS = 400

PLACEHOLDER = re.compile(r"\[\[[^\]\n]+\]\]")
_FENCE = re.compile(r"```.*?```", re.DOTALL)
_INLINE = re.compile(r"`[^`\n]*`")
_IMPORT = re.compile(r"(?<![\w`/@.-])@([A-Za-z0-9_./-]+\.md)\b")


def tokens(text: str) -> int:
    return max(1, round(len(text) / CHARS_PER_TOKEN))


def imports_of(text: str):
    """Arquivos importados com @ (fora de blocos e trechos de código)."""
    clean = _INLINE.sub("", _FENCE.sub("", text))
    seen, out = set(), []
    for ref in _IMPORT.findall(clean):
        if ref not in seen:
            seen.add(ref)
            out.append(ref)
    return out


def resolve(ref: str, base_dirs):
    # O CLAUDE.md já escreve os caminhos finais (docs/...), mas durante a
    # documentação os arquivos estão todos na mesma pasta: tenta os dois.
    for base in base_dirs:
        for cand in (base / ref, base / Path(ref).name):
            if cand.exists():
                return cand
    return None


def analyze(project_dir: Path):
    """Devolve (bloqueios, avisos, linhas_do_relatório)."""
    blockers, warnings, report = [], [], []
    files = project_files(project_dir)
    kit_root = locate_kit_root(project_dir)

    # ---- Carregado em toda sessão ------------------------------------------
    always = []  # (rótulo, linhas, tokens)
    if CLAUDE_MD in files:
        claude_path = files[CLAUDE_MD]
        text = read(claude_path)
        n = len(text.splitlines())
        always.append((CLAUDE_MD, n, tokens(text)))
        if n > CLAUDE_MAX_LINES:
            warnings.append(f"{CLAUDE_MD} tem {n} linhas — acima de ~{CLAUDE_MAX_LINES} a aderência cai e o custo sobe em toda sessão")
        bases = [claude_path.parent, project_dir]
        for ref in imports_of(text):
            target = resolve(ref, bases)
            if target is None:
                continue
            t = read(target)
            always.append((f"@{ref}", len(t.splitlines()), tokens(t)))
    else:
        report.append("(CLAUDE.md não encontrado)")

    rules_dir = kit_root / ".claude" / "rules" if kit_root else None
    rule_files = sorted(rules_dir.glob("*.md")) if rules_dir and rules_dir.is_dir() else []
    scoped, unscoped = [], []
    for rp in rule_files:
        fields, _ = split_frontmatter(read(rp))
        (scoped if fields.get("paths") else unscoped).append(rp)
    for rp in unscoped:
        t = read(rp)
        always.append((f".claude/rules/{rp.name} (sem paths)", len(t.splitlines()), tokens(t)))

    total = sum(t for _, _, t in always)
    report.append("Carregado no início de TODA sessão:")
    for label, n, t in always:
        report.append(f"  {label:<44} {n:>5} linhas  ~{t:>6} tokens")
    report.append(f"  {'TOTAL':<44} {'':>5}         ~{total:>6} tokens")
    if total > ALWAYS_LOADED_WARN_TOKENS:
        warnings.append(
            f"O que é carregado em toda sessão soma ~{total} tokens (alerta acima de ~{ALWAYS_LOADED_WARN_TOKENS}) — "
            "corte linhas do CLAUDE.md, tire imports com @ e mova detalhe para documentos sob demanda"
        )

    # ---- Memória do agente: STATE.md e LEARNINGS.md -------------------------
    # Medidos sempre (importados ou não) e em bytes: o teto é o que o hook
    # check-memory-size.py impõe durante a implementação.
    report.append("")
    report.append("Memória do agente (teto em bytes, imposto pelo hook):")
    for name, limit in MEMORY_MAX_BYTES.items():
        if name not in files:
            continue
        path = files[name]
        size = path.stat().st_size
        mark = "  ← ACIMA DO TETO" if size > limit else ""
        report.append(f"  {name:<34} {size / 1024:>6.1f} KB  (teto {limit / 1024:.0f} KB){mark}")
        if size > limit:
            blockers.append(
                f"{name} tem {size / 1024:.1f} KB (teto {limit / 1024:.0f} KB) e é carregado em toda sessão — "
                f"mova o excedente para {ARCHIVE_DIR}/{ARCHIVE_FILES[name]} (mover não apaga nada)"
            )
        if name == "LEARNINGS.md":
            longs = [i for i, line in enumerate(read(path).splitlines(), 1)
                     if len(line) > LEARNINGS_ITEM_MAX_CHARS and not line.lstrip().startswith(("<!--", "-->"))]
            if longs:
                warnings.append(
                    f"LEARNINGS.md tem {len(longs)} linha(s) com mais de {LEARNINGS_ITEM_MAX_CHARS} caracteres "
                    f"(ex.: linha {longs[0]}) — encurte o item e leve o detalhe para {ARCHIVE_DIR}/{ARCHIVE_FILES[name]}"
                )
    if any(n in files for n in MEMORY_MAX_BYTES):
        archive_dirs = [project_dir / ARCHIVE_DIR]
        if kit_root is not None:
            archive_dirs.append(kit_root / "docs" / ARCHIVE_DIR)
        for name, arch in ARCHIVE_FILES.items():
            if not any((d / arch).exists() for d in archive_dirs):
                warnings.append(
                    f"{ARCHIVE_DIR}/{arch} não existe — sem destino para o que sai do {name}, o agente acumula nele "
                    "(modelo em assets/context-kit/archive/)"
                )

    # ---- Documentos sob demanda --------------------------------------------
    heavy = []
    report.append("")
    report.append("Documentos sob demanda (lidos só quando a tarefa pedir):")
    always_names = {Path(lbl.lstrip("@")).name for lbl, _, _ in always}
    rows = []
    for name, path in sorted(files.items()):
        if name == CLAUDE_MD or name in always_names:
            continue
        t = read(path)
        n = len(t.splitlines())
        rows.append((name, n, tokens(t)))
        if n > DOC_SPLIT_LINES and name != PROJECT_FILENAME:
            heavy.append((name, n))
    for name, n, t in sorted(rows, key=lambda r: -r[1]):
        mark = "  ← considere dividir por módulo" if (n > DOC_SPLIT_LINES and name != PROJECT_FILENAME) else ""
        mark = mark or ("  (fonte de verdade: nunca ler inteiro, consultar por ID)" if name == PROJECT_FILENAME and n > DOC_SPLIT_LINES else "")
        report.append(f"  {name:<34} {n:>5} linhas  ~{t:>6} tokens{mark}")
    for name, n in heavy:
        warnings.append(
            f"{name} tem {n} linhas (> {DOC_SPLIT_LINES}) — divida por módulo em {name[:-3]}-<MODULO>.md "
            "(o arquivo principal vira índice) e registre no CONTEXT-MAP.md"
        )

    # ---- CONTEXT-MAP.md ----------------------------------------------------
    report.append("")
    if CONTEXT_MAP not in files:
        blockers.append(f"{CONTEXT_MAP} não existe — sem o mapa, o agente decide sozinho o que explorar a cada tarefa (ver references/documents/context-architecture.md)")
        report.append(f"{CONTEXT_MAP}: ausente")
    else:
        cm_text = read(files[CONTEXT_MAP])
        n = len(cm_text.splitlines())
        report.append(f"{CONTEXT_MAP}: {n} linhas")
        if n > CONTEXT_MAP_MAX_LINES:
            warnings.append(f"{CONTEXT_MAP} tem {n} linhas (> {CONTEXT_MAP_MAX_LINES}) — um índice grande deixa de ser índice")
        if CLAUDE_MD in files and any(Path(r).name == CONTEXT_MAP for r in imports_of(read(files[CLAUDE_MD]))):
            warnings.append(f"{CONTEXT_MAP} não deve ser importado com @ — ele existe para ser aberto sob demanda")
        for ph in sorted(set(PLACEHOLDER.findall(cm_text))):
            blockers.append(f"{CONTEXT_MAP} ainda tem o marcador {ph}")

    # ---- CONTEXT-LOG.md ----------------------------------------------------
    if CONTEXT_LOG in files:
        n = len(read(files[CONTEXT_LOG]).splitlines())
        if n > CONTEXT_LOG_MAX_LINES:
            warnings.append(f"{CONTEXT_LOG} tem {n} linhas (> {CONTEXT_LOG_MAX_LINES}) — resuma as linhas das ondas concluídas")
        if CLAUDE_MD in files and any(Path(r).name == CONTEXT_LOG for r in imports_of(read(files[CLAUDE_MD]))):
            warnings.append(f"{CONTEXT_LOG} não deve ser importado com @ — é aberto só para acrescentar uma linha por tarefa")

    # ---- Kit .claude/ ------------------------------------------------------
    report.append("")
    if kit_root is None:
        warnings.append(".claude/ não existe — sem settings.json, regras por caminho e subagents, as regras de leitura do CLAUDE.md viram só instrução (o modelo pode ignorá-las)")
        report.append(".claude/: ausente")
    else:
        kit = kit_root / ".claude"
        report.append(f".claude/ em {kit_root}")
        settings = kit / "settings.json"
        if not settings.exists():
            warnings.append(".claude/settings.json não existe — nada bloqueia a leitura de build, lockfiles e .env")
        else:
            try:
                data = json.loads(read(settings))
            except json.JSONDecodeError as e:
                blockers.append(f".claude/settings.json não é JSON válido ({e.msg}, linha {e.lineno})")
                data = {}
            deny = [d for d in (data.get("permissions", {}) or {}).get("deny", []) if isinstance(d, str)]
            reads = [d for d in deny if d.startswith("Read(")]
            report.append(f"  settings.json: {len(reads)} regra(s) de bloqueio de leitura")
            if data and not reads:
                warnings.append(".claude/settings.json não tem nenhuma regra Read em permissions.deny — build, lockfiles e gerados continuam legíveis")
            if reads and not any(".env" in d for d in reads):
                warnings.append(".claude/settings.json não bloqueia a leitura de .env — segredo no contexto é vazamento")
            for ph in sorted(set(PLACEHOLDER.findall(read(settings)))):
                blockers.append(f".claude/settings.json ainda tem o marcador {ph}")
            hooks = data.get("hooks", {}) if isinstance(data, dict) else {}
            wired = {ev for ev in ("PostToolUse", "Stop") if MEMORY_HOOK_SCRIPT in json.dumps(hooks.get(ev, []))}
            report.append(f"  hooks de tamanho da memória: {', '.join(sorted(wired)) or 'nenhum'}")
            if "PostToolUse" not in wired:
                blockers.append(
                    f".claude/settings.json não liga o hook PostToolUse de {MEMORY_HOOK_SCRIPT} — sem ele o STATE.md e o "
                    "LEARNINGS.md crescem a cada tarefa e o limite vira só instrução (trecho em assets/context-kit/settings.json)"
                )
            elif "Stop" not in wired:
                warnings.append(f".claude/settings.json não liga o hook Stop de {MEMORY_HOOK_SCRIPT} — ele pega o que foi escrito por fora das ferramentas de edição")

        report.append(f"  rules/: {len(rule_files)} arquivo(s), {len(scoped)} com paths")
        for rp in rule_files:
            if rp.name.startswith("_"):
                warnings.append(f".claude/rules/{rp.name} parece o modelo — apague-o ou renomeie para o módulo")
                continue
            t = read(rp)
            fields, _ = split_frontmatter(t)
            n = len(t.splitlines())
            if n > RULE_MAX_LINES:
                warnings.append(f".claude/rules/{rp.name} tem {n} linhas (> {RULE_MAX_LINES}) — regra por caminho enxuta ou vira ruído")
            if not fields.get("paths"):
                warnings.append(f".claude/rules/{rp.name} não tem `paths:` — sem isso ela carrega em toda sessão, como se fosse CLAUDE.md")
            for ph in sorted(set(PLACEHOLDER.findall(t))):
                blockers.append(f".claude/rules/{rp.name} ainda tem o marcador {ph}")

        agents_dir = kit / "agents"
        agent_files = sorted(agents_dir.glob("*.md")) if agents_dir.is_dir() else []
        report.append(f"  agents/: {len(agent_files)} subagent(s)")
        if not agent_files:
            warnings.append(".claude/agents/ vazio — sem subagents, saída de teste e leitura de especificação entram no contexto principal")
        for ap in agent_files:
            t = read(ap)
            fields, _ = split_frontmatter(t)
            for need in ("name", "description"):
                if not fields.get(need):
                    blockers.append(f".claude/agents/{ap.name}: campo obrigatório '{need}' ausente no cabeçalho")
            if not fields.get("tools"):
                warnings.append(f".claude/agents/{ap.name}: sem `tools` o subagent herda todas as ferramentas — restrinja ao que ele precisa")
            if not fields.get("maxTurns"):
                warnings.append(f".claude/agents/{ap.name}: sem `maxTurns` um subagent em laço não tem teto de gasto")
            for ph in sorted(set(PLACEHOLDER.findall(t))):
                blockers.append(f".claude/agents/{ap.name} ainda tem o marcador {ph}")

        skills_dir = kit / "skills"
        skill_dirs = sorted(d for d in skills_dir.iterdir() if d.is_dir()) if skills_dir.is_dir() else []
        report.append(f"  skills/: {len(skill_dirs)} skill(s) de projeto")
        if len(skill_dirs) > SKILL_MAX_COUNT:
            warnings.append(f".claude/skills/ tem {len(skill_dirs)} skills (> {SKILL_MAX_COUNT}) — cada descrição entra no contexto em todo turno")
        for sd in skill_dirs:
            sk = sd / "SKILL.md"
            if sd.name.startswith("_"):
                warnings.append(f".claude/skills/{sd.name} parece o modelo — apague-o ou renomeie para a rotina")
                continue
            if not sk.exists():
                blockers.append(f".claude/skills/{sd.name}/SKILL.md não existe")
                continue
            t = read(sk)
            fields, _ = split_frontmatter(t)
            desc = fields.get("description") or ""
            if not desc:
                blockers.append(f".claude/skills/{sd.name}: sem `description` — sem ela o agente não sabe quando usar a skill")
            elif len(desc) > SKILL_DESC_WARN_CHARS:
                warnings.append(f".claude/skills/{sd.name}: descrição de {len(desc)} caracteres (> {SKILL_DESC_WARN_CHARS}) — ela fica no contexto em todo turno")
            if len(t.splitlines()) > SKILL_MAX_LINES:
                warnings.append(f".claude/skills/{sd.name}/SKILL.md tem {len(t.splitlines())} linhas (> {SKILL_MAX_LINES})")
            for ph in sorted(set(PLACEHOLDER.findall(t))):
                blockers.append(f".claude/skills/{sd.name}/SKILL.md ainda tem o marcador {ph}")

        if (kit / "hooks" / "log-reads.sh").exists() and "log-reads" not in read(settings) if settings.exists() else False:
            warnings.append(".claude/hooks/log-reads.sh existe, mas o hook não está ligado no settings.json (trecho em assets/context-kit/settings.reads-log.json)")

        mem_script = kit_root / "scripts" / MEMORY_HOOK_SCRIPT
        if not mem_script.exists():
            blockers.append(f"scripts/{MEMORY_HOOK_SCRIPT} não existe — o hook de tamanho do STATE.md e do LEARNINGS.md não tem o que executar")
        else:
            report.append(f"  scripts/{MEMORY_HOOK_SCRIPT}: presente")
        size_script = kit_root / "scripts" / "check-file-size.sh"
        if not size_script.exists():
            warnings.append("scripts/check-file-size.sh não existe — nada impede arquivo de código de crescer sem limite")
        else:
            report.append("  scripts/check-file-size.sh: presente")

    return blockers, warnings, report


def main():
    if len(sys.argv) != 2:
        print("Uso: python context_budget.py <pasta-do-projeto>")
        sys.exit(1)
    project_dir = Path(sys.argv[1])
    if not project_dir.is_dir():
        print(f"❌ Pasta de projeto não encontrada: {project_dir}")
        sys.exit(1)

    blockers, warnings, report = analyze(project_dir)
    print(f"📁 Projeto: {project_dir}\n")
    print("\n".join(report))
    if blockers:
        print(f"\n🔴 {len(blockers)} bloqueio(s):\n")
        for b in blockers:
            print(f"  • {b}")
    if warnings:
        print(f"\n🟡 {len(warnings)} aviso(s):\n")
        for w in warnings:
            print(f"  • {w}")
    if not blockers and not warnings:
        print("\n🟢 Arquitetura de contexto em ordem.")
    print("\n(Tokens: estimativa grosseira, caracteres/4.)")
    sys.exit(1 if blockers else 0)


if __name__ == "__main__":
    main()
