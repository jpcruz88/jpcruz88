#!/usr/bin/env python3
"""Actualiza la sección de repos del README del perfil (estilo simonw/simonw).

Solo usa la biblioteca estándar. Lista únicamente repos públicos propios
(no forks, no archivados), así que nunca expone repos privados.
"""
import json
import os
import pathlib
import re
import urllib.request

USER = "jpcruz88"
MAX_REPOS = 6
ROOT = pathlib.Path(__file__).parent.resolve()


def api(path):
    req = urllib.request.Request(
        f"https://api.github.com{path}",
        headers={"Accept": "application/vnd.github+json", "User-Agent": f"{USER}-profile-readme"},
    )
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def fetch_repos():
    repos = api(f"/users/{USER}/repos?type=owner&sort=pushed&direction=desc&per_page=100")
    own = [
        r for r in repos
        if not r["fork"] and not r["archived"] and r["name"].lower() != USER.lower()
    ]
    return own[:MAX_REPOS]


def render(repos):
    if not repos:
        return "_Pronto más proyectos aquí · More projects coming soon._"
    lines = []
    for r in repos:
        desc = f" — {r['description']}" if r.get("description") else ""
        lang = f" · `{r['language']}`" if r.get("language") else ""
        stars = f" · ⭐ {r['stargazers_count']}" if r.get("stargazers_count") else ""
        lines.append(f"- [{r['name']}]({r['html_url']}){desc}{lang}{stars} · {r['pushed_at'][:10]}")
    return "\n".join(lines)


def replace_chunk(content, marker, chunk):
    pattern = re.compile(
        rf"(<!-- {marker} starts -->)(.*?)(<!-- {marker} ends -->)", re.DOTALL
    )
    return pattern.sub(lambda m: f"{m.group(1)}\n{chunk}\n{m.group(3)}", content)


if __name__ == "__main__":
    readme_path = ROOT / "README.md"
    content = readme_path.read_text(encoding="utf-8")
    content = replace_chunk(content, "repos", render(fetch_repos()))
    readme_path.write_text(content, encoding="utf-8")
