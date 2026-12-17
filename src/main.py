import shutil
import tempfile
from pathlib import Path

from mdblock import generate_pages_recursive


def build(root):
    root = Path(root)
    template = root / "template.html"
    content = root / "content"
    static = root / "static"
    for folder in (content, static):
        if not folder.is_dir():
            raise NotADirectoryError(folder)
    layout = template.read_text(encoding="utf-8")
    if "{{ Content }}" not in layout:
        raise ValueError("Missing {{ Content }} in template.html")

    # Finish rendering before replacing the previous site.
    public = root / "public"
    with tempfile.TemporaryDirectory(dir=root) as staging:
        output = Path(staging) / "site"
        shutil.copytree(static, output)
        generate_pages_recursive(content, template, output)
        if public.exists():
            shutil.rmtree(public)
        output.rename(public)


if __name__ == "__main__":
    build(Path(__file__).resolve().parents[1])
