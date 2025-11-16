from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
import os
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from app.builder import build_site
import time

app = FastAPI()
app.mount("/images", StaticFiles(directory="public/images"), name="images")

@app.on_event("startup")
async def startup_event():
    print("[STARTUP] Building site...")
    build_site()
    start_watcher()

def start_watcher():
    class Handler(FileSystemEventHandler):
        def on_modified(self, event):
            if event.src_path.endswith((".md", ".jpg", ".png", ".jpeg", ".gif")):
                print(f"[WATCH] Changed: {event.src_path}")
                time.sleep(0.5)
                build_site()

    observer = Observer()
    observer.schedule(Handler(), path="/app/content", recursive=True)
    observer.start()
    print("[WATCH] Started")

def read_index():
    path = "public/index.html"
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return f.read()
    return "<h1>Blog not built yet</h1>"

@app.get("/", response_class=HTMLResponse)
async def root():
    return read_index()

@app.get("/blog", response_class=HTMLResponse)
async def blog_index():
    return read_index()

@app.get("/blog/{slug}", response_class=HTMLResponse)
async def article(slug: str):
    path = f"public/{slug}/index.html"
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return f.read()
    return {"detail": "Not Found"}, 404
