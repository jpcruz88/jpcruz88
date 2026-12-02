#!/usr/bin/env python3
"""Actualiza la sección de repos del README del perfil (estilo simonw/simonw).

Solo usa la biblioteca estándar. Lista únicamente repos públicos propios
(no forks, no archivados), así que nunca expone repos privados.
"""
import html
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


LANG_ICON = {
    "TypeScript": "🔷", "JavaScript": "🟨", "Python": "🐍", "Shell": "🐚",
    "Swift": "🧡", "C++": "⚙️", "C": "⚙️",
}


def card(r):
    name = html.escape(r["name"])
    url = html.escape(r["html_url"])
    desc = (r.get("description") or "").strip()
    if len(desc) > 110:
        desc = desc[:107].rstrip() + "…"
    desc = html.escape(desc) if desc else "&nbsp;"
    meta = []
    if r.get("language"):
        meta.append(f"{LANG_ICON.get(r['language'], '💠')} {html.escape(r['language'])}")
    if r.get("stargazers_count"):
        meta.append(f"⭐ {r['stargazers_count']}")
    meta.append(f"🕒 {r['pushed_at'][:10]}")
    return (
        f'<td width="50%" valign="top">'
        f'<a href="{url}" target="_blank" rel="noopener noreferrer"><b>{name}</b></a><br/>'
        f"<sub>{desc}</sub><br/>"
        f'<sub>{" · ".join(meta)}</sub>'
        f"</td>"
    )


def render(repos):
    """Cuadrícula de 2 columnas con una tarjeta por repo."""
    if not repos:
        return '<p align="center"><i>Pronto más proyectos aquí · More projects coming soon.</i></p>'
    cells = [card(r) for r in repos]
    rows = []
    for i in range(0, len(cells), 2):
        pair = cells[i:i + 2]
        if len(pair) == 1:
            pair.append('<td width="50%"></td>')
        rows.append("<tr>" + "".join(pair) + "</tr>")
    return "<table>\n" + "\n".join(rows) + "\n</table>"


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
