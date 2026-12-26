"""Build a local inventory without executing skill files."""
import argparse
import html
import json
import re
from pathlib import Path
from typing import Any


def parse_frontmatter(md_path: Path) -> dict[str, Any]:
    meta: dict[str, Any] = {
        "name": md_path.parent.name,
        "description": "",
        "version": "",
        "lines": 0,
        "bytes": 0,
        "has_skill_md": False,
    }
    if not md_path.is_file():
        return meta
    try:
        text = md_path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return meta

    meta["has_skill_md"] = True
    meta["lines"] = len(text.splitlines())
    meta["bytes"] = len(text.encode("utf-8"))

    if text.startswith("---"):
        end_idx = text.find("\n---", 3)
        if end_idx != -1:
            fm = text[3:end_idx]
            cur_key = None
            cur_val: list[str] = []

            def flush():
                if cur_key in {"name", "version", "description"}:
                    val = " ".join(x.strip() for x in cur_val).strip().strip('"').strip("'")
                    meta[cur_key] = val

            for line in fm.splitlines():
                m = re.match(r"^([a-zA-Z0-9_-]+):\s*(.*)$", line)
                if m:
                    flush()
                    cur_key = m.group(1)
                    raw = m.group(2).strip()
                    if raw in (">", "|", ">-", "|-"):
                        cur_val = []
                    else:
                        cur_val = [raw]
                elif cur_key and (line.startswith(" ") or line.startswith("\t")):
                    cur_val.append(line.strip())
            flush()
    return meta


def inventory(roots):
    """Inspect direct children of trusted roots. Report broken links too."""
    rows = []
    for root in roots:
        for path in sorted(root.iterdir()):
            file = path / "SKILL.md"
            try:
                path.resolve(strict=True)
            except (OSError, RuntimeError):
                if path.is_symlink():
                    rows.append(dict(root=root.name, name=path.name, status="broken",
                                     description="", version="", lines=0))
                continue
            if not file.is_file():
                continue
            meta = parse_frontmatter(file)
            rows.append(dict(root=root.name, name=meta["name"], version=meta["version"],
                             description=meta["description"], lines=meta["lines"],
                             status="linked" if path.is_symlink() else "local"))
    return rows


def render(rows):
    headers = ("name", "root", "status", "version", "lines", "description")
    table = "".join("<tr>" + "".join("<td>" + html.escape(str(row[k])) + "</td>"
                                     for k in headers) + "</tr>" for row in rows)
    return """<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Skill Console</title>
<style>
body{margin:5vw auto;width:90%;max-width:1100px;font:16px/1.5 system-ui;color:#192d36}
h1{letter-spacing:-.04em;margin-bottom:0}input{font:inherit;padding:.6em;width:min(100%,30em)}
div{overflow:auto}table{border-collapse:collapse;width:100%;margin-top:1.6em}
td,th{padding:.8em;text-align:left;border-bottom:1px solid #cbd7de}
th{color:#126356;text-transform:capitalize;background:#eef8f5}
td:first-child{font-weight:600}tr:hover{background:#f6f9fa}
</style>
<h1>Skill Console</h1>
<p id="summary"></p><input id="filter" type="search" placeholder="Filter by skill, folder, or status" aria-label="Filter">
<div><table><thead><tr>""" + "".join("<th>"+h+"</th>" for h in headers) + """</tr></thead>
<tbody>""" + table + """</tbody></table></div>
<script>
const search = document.getElementById('filter');
const rows = [...document.querySelectorAll('tbody tr')];
function update() {
    for (const row of rows) row.hidden = !row.textContent.toLowerCase().includes(search.value.toLowerCase());
    document.getElementById('summary').textContent = rows.filter(r => !r.hidden).length + ' of ' + rows.length + ' skills';
}
search.addEventListener('input', update);
update();
</script></html>"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("roots", nargs="+", type=Path)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    skills = inventory(args.roots)
    print(json.dumps(skills, indent=2) if args.json else render(skills))
