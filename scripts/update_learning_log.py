"""Refresh the learning-log section of README.md from VIKRAM5555/ai-engineer-learning-log."""
import json, os, re, urllib.request

REPO = "VIKRAM5555/ai-engineer-learning-log"
TOKEN = os.environ.get("GITHUB_TOKEN", "")


def get(url):
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json", "User-Agent": "profile-refresh"})
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req) as r:
        return r.read().decode()


entries = sorted(
    f["name"] for f in json.loads(get(f"https://api.github.com/repos/{REPO}/contents/log"))
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}\.md", f["name"])
)
latest = entries[-1]
text = get(f"https://raw.githubusercontent.com/{REPO}/main/log/{latest}")

position = re.search(r"\*\*Roadmap position:\*\*\s*(.+)", text)
nxt = re.search(r"^## Next\s*\n+(.+)$", text, re.M)
today = re.search(r"^## Today\s*\n+((?:- .+\n?)+)", text, re.M)
first_today = today.group(1).splitlines()[0][2:].strip() if today else ""

date = latest[:-3]
block = "\n".join([
    "<!--LOG:START-->",
    "| Days logged | Latest entry | Where I am | Up next |",
    "| :---: | :---: | --- | --- |",
    f"| **{len(entries)}** | [{date}](https://github.com/{REPO}/blob/main/log/{latest}) | "
    f"{position.group(1).strip() if position else '-'} | {nxt.group(1).strip() if nxt else '-'} |",
    "",
    f"> Latest: {first_today}" if first_today else "",
    "<!--LOG:END-->",
])

readme = open("README.md", encoding="utf-8").read()
readme = re.sub(r"<!--LOG:START-->.*?<!--LOG:END-->", lambda _: block, readme, flags=re.S)
open("README.md", "w", encoding="utf-8").write(readme)
print(f"{len(entries)} entries, latest {latest}")
