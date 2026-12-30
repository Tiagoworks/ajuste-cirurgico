#!/usr/bin/env python3
"""Guarda deterministico de git diff (stdlib).

Inspeciona git diff (working tree, --staged ou --diff-file), contabiliza
arquivos e linhas alteradas (--max-files default 10, --max-lines default 400)
e sinaliza linhas adicionadas com console.log, debugger, print(, TODO/FIXME
orfaos ou padroes de segredos hardcoded.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

DIFF_FILE_RE = re.compile(r'^diff --git (?:"a/(.+?)"|a/(.+?)) (?:"b/(.+?)"|b/(.+?))$')
PLUS_FILE_RE = re.compile(r'^\+\+\+ (?:"?(?:b/)?([^"\t\r\n]+)"?)')
CONSOLE_LOG_RE = re.compile(r"\bconsole\.log\s*\(")
DEBUGGER_RE = re.compile(r"\bdebugger\b")
PRINT_RE = re.compile(r"(?<![A-Za-z0-9_.])print\s*\(")
DEF_PRINT_RE = re.compile(r"^\s*(?:async\s+)?def\s+print\s*\(")
COMMENT_TODO_RE = re.compile(r"(?://|#|/\*|\*|<!--|--).*?\b(?:TODO|FIXME)\b(?!\s*\([^)]+\))")

JS_EXTS = {".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".vue", ".svelte", ".html"}
DOC_EXTS = {".md", ".markdown", ".txt", ".rst"}

SECRET_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("aws_key", re.compile(r"(?:AKIA|ASIA)[0-9A-Z]{16}")),
    ("github_tok", re.compile(r"(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})")),
    ("google_key", re.compile(r"AIza[0-9A-Za-z\-_]{35}")),
    ("ai_key", re.compile(r"sk-(?:proj-|ant-[A-Za-z0-9_-]+-)?[A-Za-z0-9_-]{20,}")),
    ("stripe_key", re.compile(r"(?:sk|rk)_live_[0-9A-Za-z]{16,}")),
    ("priv_key_hdr", re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH |PGP )?PRIVATE KEY-----")),
    ("hardcoded_assign", re.compile(r'''(?i)\b(?:api_?key|secret_?key|access_?token|auth_?token|client_?secret|password)\b\s*[:=]\s*['"]([^'"\s]{12,})['"]''')),
]
PLACEHOLDER_HINTS = ("your_", "seu_", "example", "sample", "placeholder", "changeme", "dummy", "fake", "xxx", "<", "${", "{{")


def load_diff(staged: bool, diff_file: str | None) -> tuple[str, str]:
    if diff_file:
        if diff_file == "-":
            return sys.stdin.read(), "stdin"
        path = Path(diff_file)
        if not path.is_file():
            raise FileNotFoundError(f"Arquivo de diff nao encontrado: {diff_file}")
        return path.read_text(encoding="utf-8", errors="replace"), diff_file
    cmd = ["git", "diff"]
    if staged:
        cmd.append("--staged")
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or "git diff falhou")
    return proc.stdout, "git diff --staged" if staged else "git diff"


def is_placeholder(text: str) -> bool:
    low = text.lower()
    return any(h in low for h in PLACEHOLDER_HINTS)


def inspect_diff(diff_text: str, max_files: int, max_lines: int) -> dict[str, Any]:
    files_changed: list[str] = []
    current_file = "<desconhecido>"
    added_lines = 0
    removed_lines = 0
    findings: list[dict[str, Any]] = []

    def register_file(path_str: str) -> None:
        nonlocal current_file
        current_file = path_str
        if path_str != "/dev/null" and path_str not in files_changed:
            files_changed.append(path_str)

    for line in diff_text.splitlines():
        m = DIFF_FILE_RE.match(line)
        if m:
            target = m.group(3) or m.group(4) or m.group(1) or m.group(2)
            register_file(target)
            continue
        if line.startswith("+++ "):
            pm = PLUS_FILE_RE.match(line)
            if pm:
                target = pm.group(1).strip()
                if target != "/dev/null":
                    register_file(target)
            continue
        if line.startswith("--- ") or line.startswith("@@ "):
            continue
        if line.startswith("+"):
            added_lines += 1
            body = line[1:]
            ext = Path(current_file).suffix.lower()
            if ext in JS_EXTS:
                if CONSOLE_LOG_RE.search(body):
                    findings.append({"code": "CONSOLE_LOG", "severity": "FAIL", "file": current_file, "line": body.strip()[:100]})
                if DEBUGGER_RE.search(body):
                    findings.append({"code": "DEBUGGER", "severity": "FAIL", "file": current_file, "line": body.strip()[:100]})
            if ext == ".py" and PRINT_RE.search(body) and not DEF_PRINT_RE.match(body):
                findings.append({"code": "PYTHON_PRINT", "severity": "WARN", "file": current_file, "line": body.strip()[:100]})
            if ext not in DOC_EXTS and COMMENT_TODO_RE.search(body):
                findings.append({"code": "ORPHAN_TODO", "severity": "WARN", "file": current_file, "line": body.strip()[:100]})
            for label, pat in SECRET_PATTERNS:
                sm = pat.search(body)
                candidate = sm.group(1) if sm and sm.lastindex else (sm.group(0) if sm else "")
                if sm and not is_placeholder(candidate):
                    findings.append(
                        {
                            "code": f"SECRET_{label.upper()}",
                            "severity": "FAIL",
                            "file": current_file,
                            "line": "<linha com segredo redigida>",
                        }
                    )
        elif line.startswith("-"):
            removed_lines += 1

    total_lines = added_lines + removed_lines
    if len(files_changed) > max_files:
        findings.append(
            {
                "code": "MAX_FILES_EXCEEDED",
                "severity": "FAIL",
                "file": "*",
                "line": f"{len(files_changed)} arquivos alterados (limite: {max_files}).",
            }
        )
    if total_lines > max_lines:
        findings.append(
            {
                "code": "MAX_LINES_EXCEEDED",
                "severity": "FAIL",
                "file": "*",
                "line": f"{total_lines} linhas alteradas (limite: {max_lines}).",
            }
        )

    fail_count = sum(1 for f in findings if f["severity"] == "FAIL")
    warn_count = sum(1 for f in findings if f["severity"] == "WARN")
    return {
        "status": "FAIL" if fail_count > 0 else "PASS",
        "files_changed": len(files_changed),
        "added_lines": added_lines,
        "removed_lines": removed_lines,
        "total_lines": total_lines,
        "max_files": max_files,
        "max_lines": max_lines,
        "fail_count": fail_count,
        "warn_count": warn_count,
        "findings": findings,
    }


def emit_error(message: str, as_json: bool) -> int:
    if as_json:
        print(json.dumps({"status": "ERROR", "error": message}, ensure_ascii=False, indent=2))
    else:
        print(f"ERRO: {message}", file=sys.stderr)
    return 2


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Inspeciona git diff verificando limites de escopo e higiene de linhas adicionadas."
    )
    parser.add_argument("--staged", action="store_true", help="Inspeciona git diff --staged.")
    parser.add_argument("--diff-file", default=None, help="Arquivo .diff para inspecionar (ou '-' para stdin).")
    parser.add_argument("--max-files", type=int, default=10, help="Limite de arquivos alterados (padrao: 10).")
    parser.add_argument("--max-lines", type=int, default=400, help="Limite de linhas alteradas (padrao: 400).")
    parser.add_argument("--json", action="store_true", help="Emite saida em JSON estruturado.")
    args = parser.parse_args()

    if args.max_files < 1 or args.max_lines < 1:
        return emit_error("--max-files e --max-lines devem ser >= 1.", args.json)

    try:
        diff_text, source = load_diff(args.staged, args.diff_file)
    except (OSError, RuntimeError) as exc:
        return emit_error(str(exc), args.json)

    result = inspect_diff(diff_text, args.max_files, args.max_lines)
    result["source"] = source

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(
            f"diff_guard: {result['status']} | fonte={source} | arquivos={result['files_changed']}/{args.max_files} "
            f"| linhas={result['total_lines']}/{args.max_lines} (+{result['added_lines']}/-{result['removed_lines']}) "
            f"| fails={result['fail_count']} | warns={result['warn_count']}"
        )
        for f in result["findings"]:
            print(f"  [{f['severity']}] {f['code']} ({f['file']}): {f['line']}")
        if not result["findings"]:
            print("  Diff limpo.")

    return 1 if result["status"] == "FAIL" else 0


if __name__ == "__main__":
    raise SystemExit(main())
