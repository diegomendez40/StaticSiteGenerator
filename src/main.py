import shutil
from pathlib import Path

from mdblock import generate_pages_recursive


def build(root):
    public = root / "public"
    if public.exists():
        shutil.rmtree(public)
    shutil.copytree(root / "static", public)
    generate_pages_recursive(root / "content", root / "template.html", public)


if __name__ == "__main__":
    build(Path(__file__).resolve().parents[1])
