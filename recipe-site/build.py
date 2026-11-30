#!/usr/bin/env python3
"""Turn recipe.txt into public/index.html (plain HTML + schema.org JSON-LD)."""
import html, json, re, sys
from pathlib import Path

root = Path(__file__).parent
text = (root / "recipe.txt").read_text(encoding="utf-8")

meta, sections, current = {}, {"ingredients": [], "instructions": []}, None
for line in text.splitlines():
    s = line.strip()
    if not s:
        continue
    low = s.lower().rstrip(":")
    if low in sections and s.endswith(":"):
        current = low
        continue
    m = re.match(r"^(title|description|servings|prep|cook):\s*(.*)$", s, re.I)
    if m and current is None:
        meta[m.group(1).lower()] = m.group(2)
    elif current:
        sections[current].append(re.sub(r"^(?:[-*•]|\d+[.)])\s*", "", s))

title = meta.get("title", "Recipe")

def iso(d):
    """'1 hour 30 minutes' -> 'PT1H30M' (best effort)."""
    if not d:
        return None
    h = re.search(r"(\d+)\s*h", d, re.I)
    m = re.search(r"(\d+)\s*m", d, re.I)
    if not (h or m):
        return None
    return "PT" + (f"{h.group(1)}H" if h else "") + (f"{m.group(1)}M" if m else "")

ld = {
    "@context": "https://schema.org",
    "@type": "Recipe",
    "name": title,
    "description": meta.get("description", ""),
    "recipeYield": meta.get("servings", ""),
    "prepTime": iso(meta.get("prep")),
    "cookTime": iso(meta.get("cook")),
    "recipeIngredient": sections["ingredients"],
    "recipeInstructions": [{"@type": "HowToStep", "text": t} for t in sections["instructions"]],
}
ld = {k: v for k, v in ld.items() if v}
e = html.escape
li = lambda items: "\n".join(f"      <li>{e(i)}</li>" for i in items)
facts = " · ".join(
    f"{l}: {e(meta[k])}" for k, l in [("servings", "Serves"), ("prep", "Prep"), ("cook", "Cook")] if k in meta
)
instr = (
    "    <h2>Instructions</h2>\n    <ol>\n" + li(sections["instructions"]) + "\n    </ol>\n"
    if sections["instructions"] else ""
)
page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(title)}</title>
  <meta name="description" content="{e(meta.get('description', ''))}">
  <script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace('</', '<\\/')}</script>
  <style>body{{font:18px/1.6 system-ui,sans-serif;max-width:40rem;margin:2rem auto;padding:0 1rem}}</style>
</head>
<body>
  <article itemscope itemtype="https://schema.org/Recipe">
    <h1 itemprop="name">{e(title)}</h1>
    {f'<p itemprop="description">{e(meta["description"])}</p>' if meta.get('description') else ''}
    <p>{facts}</p>
    <h2>Ingredients</h2>
    <ul>
{li(sections['ingredients'])}
    </ul>
{instr}  </article>
</body>
</html>
"""
(root / "public").mkdir(exist_ok=True)
(root / "public" / "index.html").write_text(page, encoding="utf-8")
(root / "public" / "recipe.txt").write_text(text, encoding="utf-8")
(root / "public" / "robots.txt").write_text("User-agent: *\nAllow: /\n")
print("Built public/index.html")
