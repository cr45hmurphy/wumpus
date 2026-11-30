# Recipe page (Cloudflare Pages)

1. Edit `recipe.txt` (format shown in the file).
2. `python3 build.py` -> writes `public/` (HTML with JSON-LD, plus raw `/recipe.txt`).
3. Deploy:
   - Quick: `npx wrangler pages deploy public --project-name my-recipe`
   - Git: connect repo in Cloudflare Pages, root directory `recipe-site`,
     build command `python3 build.py`, output directory `public`.
