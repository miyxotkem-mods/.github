"""Rebuild profile/README.md: the org's public repos, by name.

Usage: python build_index.py [ORG]      (needs the gh CLI, logged in)
       python build_index.py --test
"""
import json, subprocess, sys
from pathlib import Path

ORG = "miyxotkem-mods"


def render(repos):
    out = ["# Claude Code mods", "", "Mods, plugins and skills for Claude Code.", ""]
    for r in sorted(repos, key=lambda r: r["name"]):
        desc = f" — {r['description']}" if r["description"] else ""
        out.append(f"- [{r['name']}]({r['url']}){desc}")
    out.append("")
    return "\n".join(out)


def fetch(org):
    raw = subprocess.run(
        ["gh", "api", "--paginate", f"orgs/{org}/repos?per_page=100"],
        check=True, capture_output=True, text=True, encoding="utf-8",
    ).stdout
    repos = json.loads(raw.replace("][", ","))  # --paginate concatenates JSON arrays
    return [
        {"name": r["name"], "url": r["html_url"], "description": r["description"]}
        for r in repos if r["name"] != ".github" and not r["private"] and not r["archived"]
    ]


def test():
    r = lambda n, d=None: {"name": n, "url": f"u/{n}", "description": d}
    md = render([r("b", "Bee"), r("a")])
    assert md.index("[a](u/a)\n") < md.index("[b](u/b) — Bee"), md
    print("ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        test()
    else:
        out = Path(__file__).parent / "profile" / "README.md"
        out.parent.mkdir(exist_ok=True)
        out.write_text(render(fetch(sys.argv[1] if len(sys.argv) > 1 else ORG)), encoding="utf-8")
        print(f"wrote {out}")
