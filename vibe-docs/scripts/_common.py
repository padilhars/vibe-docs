"""
_common.py — utilidades compartilhadas pelos scripts da vibe-docs.

Existe para que os seis scripts leiam um projeto do mesmo jeito: mesmo padrão
de ID, mesma lista de tokens técnicos, mesma forma de achar o CLAUDE.md e de
ler uma seção do Blueprint. Antes cada script tinha a sua cópia, e as cópias
divergiam.

Layout aceito (ver "Layout do projeto" no SKILL.md):
  - durante a documentação: todos os .md numa pasta só;
  - depois do handoff: CLAUDE.md na raiz do repositório e o restante em docs/.
Os scripts recebem a pasta que contém o PROJECT.md e procuram o CLAUDE.md
nela ou na pasta imediatamente acima.
"""

import re
from pathlib import Path

PROJECT_FILENAME = "PROJECT.md"
CLAUDE_MD = "CLAUDE.md"
CONTEXT_MAP = "CONTEXT-MAP.md"
CONTEXT_LOG = "CONTEXT-LOG.md"

# Documentos que, passando do tamanho, podem ser divididos em partes
# (<NOME>-<MODULO>.md na mesma pasta). Para a verificação de cobertura, as
# partes contam como o documento principal.
SPLITTABLE_DOCS = {
    "BUSINESS-RULES.md", "DATA-MODEL.md", "API-SPEC.md", "TEST-STRATEGY.md", "BACKLOG.md",
}

# PREFIXO-NUMERO delimitado: "BR-10" não casa dentro de "BR-100" nem de "XBR-10".
ID_PATTERN = re.compile(r"(?<![A-Za-z0-9-])([A-Z]{1,6}-\d{1,4})(?!\d)")

STANDARD_PREFIXES = {"OBJ", "FUN", "UC", "BR", "ENT", "REQ", "PRINC", "US", "TASK", "API"}

# Nascem em documentos derivados, não no Blueprint (ver _shared-rules.md).
DOCUMENT_LOCAL_PREFIXES = {"US", "TASK", "API"}

# Casam com o padrão de ID sem serem ID de rastreabilidade.
TECH_TOKENS = {
    "AES-256", "AES-128", "SHA-256", "SHA-1", "SHA-512", "HMAC-256", "RSA-2048",
    "RSA-4096", "UTF-8", "UTF-16", "ISO-8601", "ISO-27001", "RFC-2119", "RFC-5545",
    "SPF-1", "BASE-64", "HTTP-2", "HTTP-3", "TLS-1", "OAUTH-2", "ARGON-2", "P-256",
    "ES-256", "RS-256", "HS-256", "WCAG-2", "GPT-4", "GPT-5",
}

# Mantidos pelo agente de implementação: não levam frontmatter nem versão.
AGENT_MAINTAINED = {"STATE.md", "LEARNINGS.md", "CONTEXT-LOG.md"}

# Teto de tamanho, em bytes, dos dois arquivos importados com @ pelo CLAUDE.md.
# Medido em bytes, não em linhas: uma "linha" de aprendizado pode ter 2 mil
# caracteres. Os mesmos valores são o padrão de
# assets/context-kit/scripts/check-memory-size.py (o hook que os impõe).
MEMORY_MAX_BYTES = {"STATE.md": 3072, "LEARNINGS.md": 6144}

# Arquivo morto: recebe o que sai do STATE.md e do LEARNINGS.md. Nunca importado.
# Vive em archive/ na pasta do projeto e em docs/archive/ no repositório.
ARCHIVE_DIR = "archive"
ARCHIVE_FILES = {"STATE.md": "STATE-HISTORICO.md", "LEARNINGS.md": "LEARNINGS-ARQUIVO.md"}
MEMORY_HOOK_SCRIPT = "check-memory-size.py"

# Arquivos .md comuns numa pasta de projeto que não são documentos da skill.
NOT_PROJECT_DOCS = {"README.md", "CHANGELOG.md", "LICENSE.md", "CONTRIBUTING.md"}

# Linha de marcador do template ainda não preenchida: "- BR-01: PENDENTE".
_PLACEHOLDER = re.compile(r"^\s*[-*]?\s*[A-Z]{1,6}-\d{1,4}(\s*\([^)]*\))?\s*:\s*PENDENTE\b")


def prefix_of(identifier: str) -> str:
    return identifier.split("-")[0]


def extract_ids(text: str) -> set:
    """Todos os IDs citados num texto, sem os tokens técnicos."""
    return {i for i in ID_PATTERN.findall(text) if i not in TECH_TOKENS}


def has_id(text: str, identifier: str) -> bool:
    """True se o ID aparece como ID inteiro (não como trecho de outro)."""
    return identifier in extract_ids(text)


def blueprint_ids(text: str) -> set:
    """IDs que o Blueprint realmente define.

    Ignora marcadores do template ainda em PENDENTE e IDs locais de documento
    (US/TASK/API) que o Blueprint apenas cita, por exemplo no histórico.
    """
    ids = set()
    for line in text.splitlines():
        if _PLACEHOLDER.match(line):
            continue
        ids |= extract_ids(line)
    return {i for i in ids if prefix_of(i) not in DOCUMENT_LOCAL_PREFIXES}


def section_body(lines, number):
    """Corpo da seção '## <number>. ...' do Blueprint, ou None se não existir."""
    start = None
    pattern = re.compile(rf"^##\s*{number}\.")
    for i, line in enumerate(lines):
        if pattern.match(line.strip()):
            start = i
            break
    if start is None:
        return None
    end = len(lines)
    for i in range(start + 1, len(lines)):
        if re.match(r"^##\s", lines[i].strip()):
            end = i
            break
    return "\n".join(lines[start + 1:end]).strip()


def field_value(section_text: str, label: str):
    """Valor de um campo '**Rótulo:** valor' dentro de uma seção (até o próximo campo)."""
    m = re.search(
        rf"\*\*{re.escape(label)}:?\*\*:?\s*(.*?)(?=\n\s*\*\*[^*\n]+:?\*\*|\Z)",
        section_text or "",
        re.DOTALL | re.IGNORECASE,
    )
    return m.group(1).strip() if m else None


def locate_claude_md(project_dir: Path):
    """CLAUDE.md na pasta do projeto ou, depois do handoff, na pasta acima."""
    for candidate in (project_dir / CLAUDE_MD, project_dir.resolve().parent / CLAUDE_MD):
        if candidate.exists():
            return candidate
    return None


def project_files(project_dir: Path) -> dict:
    """nome -> Path de cada documento do projeto (inclui CLAUDE.md da pasta acima)."""
    files = {
        p.name: p
        for p in sorted(project_dir.glob("*.md"))
        if p.name not in NOT_PROJECT_DOCS
    }
    claude = locate_claude_md(project_dir)
    if claude is not None:
        files[CLAUDE_MD] = claude
    return files


def resolve_doc_ref(ref: str, project_dir: Path, claude_dir=None):
    """Arquivo a que uma referência como 'docs/archive/X.md' aponta, ou None.

    O CLAUDE.md e o mapa já escrevem os caminhos finais (docs/...), mas durante
    a documentação tudo está na pasta do projeto, com o arquivo morto em archive/.
    """
    rel = Path(ref)
    parts = rel.parts[1:] if rel.parts and rel.parts[0] == "docs" else rel.parts
    candidates = []
    if claude_dir is not None:
        candidates.append(Path(claude_dir) / rel)
    candidates += [project_dir / Path(*parts) if parts else project_dir / rel, project_dir / rel.name]
    for c in candidates:
        if c.exists():
            return c
    return None


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def doc_text_with_parts(files: dict, name: str):
    """Texto de um documento somado ao de suas partes (NOME-MODULO.md), ou None.

    Documento grande pode ser dividido em partes; para conferir cobertura de ID,
    o índice e as partes valem como um documento só.
    """
    stem = name[:-3]
    parts = [
        read(p) for n, p in sorted(files.items())
        if n == name or (name in SPLITTABLE_DOCS and n.startswith(stem + "-") and n.endswith(".md"))
    ]
    return "\n".join(parts) if parts else None


def locate_kit_root(project_dir: Path):
    """Pasta que contém o .claude/ do projeto: a própria pasta ou, no layout
    final (documentos em docs/), a pasta acima. None se não existir."""
    for candidate in (project_dir, project_dir.resolve().parent):
        if (candidate / ".claude").is_dir():
            return candidate
    return None


def split_frontmatter(text: str):
    """(campos, corpo) de um arquivo com cabeçalho YAML simples.

    Entende 'chave: valor' e listas '- item' sob uma chave. Não é um parser YAML
    completo: serve para os cabeçalhos curtos de regras e subagents.
    """
    if not text.lstrip().startswith("---"):
        return {}, text
    lines = text.lstrip().splitlines()
    end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
    if end is None:
        return {}, text
    fields, key = {}, None
    for raw in lines[1:end]:
        if re.match(r"^\s*-\s+", raw) and key:
            fields.setdefault(key, [])
            if isinstance(fields[key], list):
                fields[key].append(re.sub(r"^\s*-\s+", "", raw).strip().strip("\"'"))
            continue
        m = re.match(r"^([A-Za-z_][\w-]*)\s*:\s*(.*)$", raw)
        if m:
            key = m.group(1)
            val = m.group(2).strip()
            fields[key] = val if val else []
    return fields, "\n".join(lines[end + 1:])


def critical_pendencies(blueprint_lines) -> list:
    """Pendências críticas em aberto na seção 16.

    Aceita marcador com '-', '*' ou numeração, e também itens escritos na
    mesma linha do rótulo ('**Críticas:** a; b').
    """
    body = section_body(blueprint_lines, 16)
    if not body:
        return []
    items, inside = [], False
    for raw in body.splitlines():
        line = raw.strip()
        plain = re.sub(r"[*_`#]", "", line)
        plain = re.sub(r"^\s*(?:[-•]|\d+[.)])\s*", "", plain).strip()
        low = plain.lower()
        if re.match(r"^cr[ií]ticas?\b", low):
            inside = True
            rest = re.sub(r"^cr[ií]ticas?\s*:?\s*", "", plain, flags=re.IGNORECASE)
            items += [p.strip() for p in rest.split(";") if p.strip()]
            continue
        if re.match(r"^menor(es)?\b", low):
            inside = False
            continue
        if inside and re.match(r"^\s*(?:[-*•]|\d+[.)])\s+", raw) and plain:
            items.append(plain)
    return [i for i in items if not re.match(r"^(nenhuma|n/a|—|-)\b", i.lower()) and i.lower() not in {"—", "-"}]
