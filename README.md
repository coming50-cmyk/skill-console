# Skill Console

See which Markdown skills are installed across your local tools. Build one searchable HTML file with no server, browser extension, or package installation.

    python3 console.py ./skills ./other-skills > report.html
    python3 console.py ./skills --json
    python3 -m unittest -v

Point the command at existing directories containing one folder per skill. Open the report in a browser and type **broken** to find dangling symlinks. Python 3.11 or later is recommended.

The scanner reads SKILL.md files one directory down. It recognizes simple name, description and version fields plus indented continuation lines. It skips the instructions in the body and never runs a skill.

Use trusted roots only. Symlinks may lead outside a root. The report can contain private descriptions, so keep it local. This public edition is read-only.
