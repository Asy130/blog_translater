import shutil
from pathlib import Path
from markdown import markdown
from app.translator import translate_md

CONTENT_DIR = Path("/app/content")
PUBLIC_DIR = Path("/app/public")
IMAGES_DIR = PUBLIC_DIR / "images"
TEMPLATES_DIR = Path("/app/templates")

IMAGES_DIR.mkdir(parents=True, exist_ok=True)

def build_site():
    print("[BUILD] Starting...")
    articles = []
    
    for md_file in CONTENT_DIR.glob("*.md"):
        print(f"[BUILD] Processing: {md_file.name}")

        # Копируем картинки
        img_dir = md_file.parent / "images"
        if img_dir.exists():
            for img in img_dir.iterdir():
                if img.is_file():
                    dst = IMAGES_DIR / img.name
                    shutil.copy2(img, dst)
                    print(f"[IMAGES] Copied: {img.name}")

        translated = translate_md(md_file.read_text(encoding="utf-8"), md_file)
        html_content = markdown(translated, extensions=['fenced_code', 'tables'])

        slug = md_file.stem.lower().replace(" ", "_")
        slug = "".join(c for c in slug if c.isalnum() or c in "_-")
        print(f"[SLUG] → {slug}")

        title = translated.split("\n", 1)[0].replace("# ", "").strip()

        article_dir = PUBLIC_DIR / slug
        article_dir.mkdir(parents=True, exist_ok=True)
        
        template = (TEMPLATES_DIR / "article.html").read_text(encoding="utf-8")
        article_html = template.replace("{{title}}", title).replace("{{content}}", html_content)
        
        (article_dir / "index.html").write_text(article_html, encoding="utf-8")
        print(f"[HTML] Saved: {article_dir}/index.html")

        articles.append({"title": title, "slug": slug})

    articles.sort(key=lambda x: x["title"])
    index_template = (TEMPLATES_DIR / "index.html").read_text(encoding="utf-8")
    article_list = "".join(f'<li><a href="/blog/{a["slug"]}">{a["title"]}</a></li>' for a in articles)
    index_html = index_template.replace("{{articles}}", article_list)
    (PUBLIC_DIR / "index.html").write_text(index_html, encoding="utf-8")

    print(f"[BUILD] SUCCESS: {len(articles)} articles")
    print("Open: http://localhost:8081/blog")
