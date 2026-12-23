#!/usr/bin/env python3
"""Confere o marketplace antes de publicar: catálogo, estrutura e dados sensíveis.

Uso: python3 scripts/check.py
Sai com código 1 se houver algum problema.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SENSITIVE = {
    "chave privada": r"-----BEGIN [A-Z ]*PRIVATE KEY",
    "token do GitHub": r"\b(gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})",
    "chave de API": r"\bsk-[A-Za-z0-9_-]{20,}",
    "chave da AWS": r"\bAKIA[0-9A-Z]{16}\b",
    "senha ou token": r"(?i)\b(password|passwd|senha|secret|token|api[_-]?key)[\"']?\s*[:=]\s*[\"'][^\"'<>${}\s]{8,}[\"']",
    "e-mail": r"\b[\w.+-]+@(?!users\.noreply\.github\.com)[\w-]+(?:\.[\w-]+)*\.[A-Za-z]{2,}\b",
    "pasta pessoal": r"(/Users/|/home/|C:\\Users\\)[A-Za-z0-9._-]+",
}
# git@github.com é endereço de repositório, não e-mail.
IGNORE = {"git@github.com"}


def frontmatter(path):
    match = re.match(r"---\n(.*?)\n---\n", path.read_text(encoding="utf-8"), re.S)
    return match.group(1) if match else ""


def check():
    problems = []
    catalog = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
    listed = {p["name"]: p["source"] for p in catalog["plugins"]}
    if len(listed) != len(catalog["plugins"]):
        problems.append("marketplace.json: há plugins com nome repetido")
    folders = {p.name for p in (ROOT / "plugins").iterdir() if p.is_dir()}

    for name in sorted(folders - listed.keys()):
        problems.append(f"plugins/{name}: não está no marketplace.json")
    for name, source in listed.items():
        if source != f"./plugins/{name}":
            problems.append(f"{name}: source deveria ser ./plugins/{name}")
        plugin = ROOT / "plugins" / name
        manifest = plugin / ".claude-plugin/plugin.json"
        if not manifest.is_file():
            problems.append(f"{name}: falta .claude-plugin/plugin.json")
        elif json.loads(manifest.read_text(encoding="utf-8")).get("name") != name:
            problems.append(f"{name}: o nome em plugin.json é diferente")

        skills = [d for d in (plugin / "skills").glob("*") if d.is_dir()]
        agents = list((plugin / "agents").rglob("*.md"))
        if not skills and not agents:
            problems.append(f"{name}: não tem skills nem agentes")
        for item in [d / "SKILL.md" for d in skills] + agents:
            rel = item.relative_to(ROOT)
            if not item.is_file():
                problems.append(f"{rel}: arquivo não encontrado")
                continue
            head = frontmatter(item)
            for key in ("name", "description"):
                if not re.search(rf"^{key}:\s*\S", head, re.M):
                    problems.append(f"{rel}: falta '{key}' no cabeçalho")

    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or ".git" in path.relative_to(ROOT).parts:
            continue
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except UnicodeDecodeError:
            continue
        for number, line in enumerate(lines, 1):
            for label, pattern in SENSITIVE.items():
                match = re.search(pattern, line)
                if match and match.group(0) not in IGNORE:
                    # Não mostra o valor, para não copiá-lo para o chat.
                    problems.append(f"{path.relative_to(ROOT)}:{number}: possível {label}")
    return problems


if __name__ == "__main__":
    found = check()
    print("\n".join(f"✘ {p}" for p in found) or "✔ Tudo certo")
    sys.exit(bool(found))
