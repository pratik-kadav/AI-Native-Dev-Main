"""
Boundary-aware knowledge chunker and safe codeblock filter for RAG (Ticket B3.3.1).
Chunks structured Markdown policy files in knowledge/ by `## ` section boundaries
so domain rules and exceptions are never split in half.
"""
import ast
import hashlib
import json
import logging
import os
import re
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)

_REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
DEFAULT_KNOWLEDGE_DIR = os.path.join(_REPO_ROOT, "knowledge")
DEFAULT_CHUNKS_LOG_PATH = os.path.join(_REPO_ROOT, "logs", "rag_chunks.json")

# Curated, safe-to-ingest app/ files (excludes config, crypto, auth, and RAG plumbing)
SAFE_CODE_FILES: List[Tuple[str, str]] = [
    ("app/validators/appointment_forms.py", "patient"),
    ("app/services/booking_service.py", "all"),
    ("app/services/appointment_service.py", "all"),
    ("app/routes/patient.py", "patient"),
    ("app/routes/staff.py", "staff_split"),
    ("app/routes/admin.py", "CLINIC_ADMINISTRATOR"),
    ("app/models.py", "all"),
]

_UNSAFE_CODE_PATTERNS = re.compile(
    r"(SECRET_KEY|API_KEY|PASSWORD|DATABASE_URL|FERNET|PRIVATE_KEY|DROP\s+TABLE|DELETE\s+FROM|SELECT\s+\*)",
    re.IGNORECASE,
)


@dataclass
class PolicyChunk:
    chunk_id: str
    text: str
    audience: str
    topic: str
    section: str
    source_file: str


def filter_safe_codeblocks(text: str) -> str:
    """
    Filters fenced codeblocks before embedding:
    - Removes codeblocks containing secrets, credentials, or raw SQL patterns.
    - Unwraps safe codeblocks into plain text lines so they embed cleanly.
    """
    def _replace_block(match):
        body = match.group(1).strip()
        if not body or _UNSAFE_CODE_PATTERNS.search(body):
            return "[CODEBLOCK_REDACTED]"
        return body

    return re.sub(r"```[a-zA-Z0-9_-]*\n(.*?)```", _replace_block, text, flags=re.DOTALL)


def _parse_frontmatter(raw: str) -> Tuple[Dict[str, str], str]:
    meta: Dict[str, str] = {"audience": "all", "topic": "General"}
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", raw, flags=re.DOTALL)
    if not match:
        return meta, raw
    header_block, body = match.group(1), match.group(2)
    for line in header_block.splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip().lower()] = v.strip()
    return meta, body


def _infer_staff_symbol_audience(symbol_name: str, snippet: str) -> str:
    lower = (symbol_name + "\n" + snippet).lower()
    if any(k in lower for k in ("/doctor", "practitioner_dashboard", "view_chart", "calendar_feed", "complete_appointment")):
        return "PRACTITIONER"
    return "CLINIC_RECEPTIONIST"


def _load_safe_code_chunks(repo_root: str = _REPO_ROOT) -> Tuple[List[PolicyChunk], str]:
    """
    Parses the 7 approved app/ files by top-level class/function using Python AST,
    filtering out any sensitive lines before embedding.
    """
    code_chunks: List[PolicyChunk] = []
    seen_ids = set()
    hasher = hashlib.sha256()

    for rel_path, default_audience in SAFE_CODE_FILES:
        abs_path = os.path.join(repo_root, rel_path)
        if not os.path.isfile(abs_path):
            continue
        with open(abs_path, "r", encoding="utf-8") as f:
            source = f.read()

        hasher.update(rel_path.encode("utf-8"))
        hasher.update(source.encode("utf-8"))

        lines = source.splitlines()
        try:
            tree = ast.parse(source)
        except SyntaxError:
            continue

        slug = rel_path.replace("/", "_").replace(".py", "")
        for node in tree.body:
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                continue

            sub_nodes = [node]
            if isinstance(node, ast.ClassDef):
                start = max(0, node.lineno - 1)
                end = getattr(node, "end_lineno", node.lineno)
                if sum(len(lines[i]) for i in range(start, min(end, len(lines)))) > 1500:
                    methods = [m for m in node.body if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef))]
                    if methods:
                        sub_nodes = methods

            for sub in sub_nodes:
                start = max(0, sub.lineno - 1)
                end = getattr(sub, "end_lineno", sub.lineno)
                snippet = "\n".join(lines[start:end])
                safe_lines = [
                    "[LINE_REDACTED]" if _UNSAFE_CODE_PATTERNS.search(ln) else ln
                    for ln in snippet.splitlines()
                ]
                clean_snippet = "\n".join(safe_lines).strip()
                if not clean_snippet:
                    continue

                symbol_name = f"{node.name}.{sub.name}" if sub is not node else node.name
                audience = (
                    _infer_staff_symbol_audience(symbol_name, clean_snippet)
                    if default_audience == "staff_split"
                    else default_audience
                )
                chunk_id = f"code_{slug}__{symbol_name}"
                if chunk_id in seen_ids:
                    chunk_id = f"{chunk_id}__L{sub.lineno}"
                seen_ids.add(chunk_id)
                formatted = (
                    f"[Codebase: {rel_path} | Audience: {audience} | Symbol: {symbol_name}]\n"
                    f"{clean_snippet}"
                )
                code_chunks.append(
                    PolicyChunk(
                        chunk_id=chunk_id,
                        text=formatted,
                        audience=audience,
                        topic=f"Codebase: {rel_path}",
                        section=symbol_name,
                        source_file=rel_path,
                    )
                )

    return code_chunks, hasher.hexdigest()[:16]


def load_knowledge_chunks(
    knowledge_dir: str = DEFAULT_KNOWLEDGE_DIR,
    log_path: Optional[str] = DEFAULT_CHUNKS_LOG_PATH,
    include_code: bool = True,
) -> Tuple[List[PolicyChunk], str]:
    """
    Loads and chunks all Markdown policy files in `knowledge_dir` by `## ` headings.
    Returns (chunks, policy_version_sha256).
    """
    if not os.path.isdir(knowledge_dir):
        return [], "empty"

    chunks: List[PolicyChunk] = []
    hasher = hashlib.sha256()

    for filename in sorted(os.listdir(knowledge_dir)):
        if not filename.endswith(".md"):
            continue
        filepath = os.path.join(knowledge_dir, filename)
        with open(filepath, "r", encoding="utf-8") as f:
            raw = f.read()

        hasher.update(filename.encode("utf-8"))
        hasher.update(raw.encode("utf-8"))

        meta, body = _parse_frontmatter(raw)
        audience = meta.get("audience", "all")
        topic = meta.get("topic", filename[:-3].replace("_", " ").title())

        safe_body = filter_safe_codeblocks(body.replace("\r\n", "\n"))
        sections = re.split(r"(?m)^##\s+", safe_body)

        slug_base = filename[:-3]
        for idx, sec in enumerate(sections):
            sec = sec.strip()
            if not sec:
                continue
            lines = sec.splitlines()
            heading = lines[0].strip()
            content = "\n".join(lines[1:]).strip()
            if not content:
                continue

            chunk_id = f"{slug_base}__sec_{idx}"
            formatted_text = (
                f"[Topic: {topic} | Audience: {audience} | Section: {heading}]\n{content}"
            )
            chunks.append(
                PolicyChunk(
                    chunk_id=chunk_id,
                    text=formatted_text,
                    audience=audience,
                    topic=topic,
                    section=heading,
                    source_file=filename,
                )
            )

    if include_code:
        repo_root = os.path.dirname(os.path.abspath(knowledge_dir))
        code_chunks, code_hash = _load_safe_code_chunks(repo_root=repo_root)
        chunks.extend(code_chunks)
        hasher.update(code_hash.encode("utf-8"))

    policy_version = hasher.hexdigest()[:16]
    if log_path:
        try:
            os.makedirs(os.path.dirname(log_path), exist_ok=True)
            payload = {
                "generated_at": datetime.now(timezone.utc).isoformat(),
                "knowledge_dir": knowledge_dir,
                "policy_version": policy_version,
                "chunk_count": len(chunks),
                "chunks": [asdict(c) for c in chunks],
            }
            with open(log_path, "w", encoding="utf-8") as lf:
                json.dump(payload, lf, indent=2)
            logger.info("RAG_CHUNKER_RUN version=%s chunks=%d log=%s", policy_version, len(chunks), log_path)
        except OSError as e:
            logger.warning("Failed to write chunker log to %s: %s", log_path, e)

    return chunks, policy_version


DEFAULT_FAQS_PATH = os.path.join(DEFAULT_KNOWLEDGE_DIR, "faqs.json")


def get_static_faqs(audience: str, faqs_path: str = DEFAULT_FAQS_PATH) -> List[Dict[str, str]]:
    """
    Layer 1 curated FAQs loaded from the backend-managed static file (knowledge/faqs.json).
    Zero API calls; only editable by backend developers/admins.
    """
    if not os.path.isfile(faqs_path):
        logger.warning("Static FAQ file not found at %s", faqs_path)
        return []
    with open(faqs_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data.get(audience, data.get("patient", []))
