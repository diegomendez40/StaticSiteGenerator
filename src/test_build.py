import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class BuildTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.public = self.root / "public"
        self.src = self.root / "src"
        shutil.copytree(Path(__file__).parent, self.src)
        (self.root / "static").mkdir()
        self.content = self.root / "content"
        (self.content / "post").mkdir(parents=True)
        (self.content / "index.md").write_text("# Home")
        (self.content / "post/index.md").write_text("# Post")
        self.template = self.root / "template.html"
        self.template.write_text("<title>{{ Title }}</title>{{ Content }}")

    def build(self, cwd=None):
        subprocess.run(
            [sys.executable, self.src / "main.py"], cwd=cwd or self.root,
            check=True, capture_output=True, timeout=5,
        )

    def test_clean_build(self):
        self.build()
        self.assertIn("<h1>Home</h1>", (self.public / "index.html").read_text())
        self.assertIn("<h1>Post</h1>", (self.public / "post/index.html").read_text())

    def test_import_has_no_side_effects(self):
        subprocess.run(
            [sys.executable, "-c", "import sys; sys.path.insert(0, 'src'); import main"],
            cwd=self.root, check=True, timeout=5,
        )
        self.assertFalse(self.public.exists())

    def test_external_working_directory(self):
        self.build()
        home = (self.public / "index.html").read_bytes()
        self.build(cwd=self.src)
        self.assertEqual((self.public / "index.html").read_bytes(), home)
        self.assertFalse((self.src / "public").exists())

    def test_invalid_inputs_preserve_previous_site(self):
        self.build()
        home = self.public / "index.html"
        before = home.read_bytes()
        for source in (self.template, self.content, self.root / "static"):
            with self.subTest(source=source):
                moved = source.rename(self.root / "missing")
                with self.assertRaises(subprocess.CalledProcessError):
                    self.build()
                self.assertEqual(home.read_bytes(), before)
                moved.rename(source)

    def test_mixed_files(self):
        (self.content / "notes.txt").write_text("Notes")
        self.build()
        self.assertTrue((self.public / "index.html").is_file())
        self.assertFalse((self.public / "notes.txt").is_dir())

    def test_nested_assets_keep_relative_paths_and_bytes(self):
        data = bytes(range(256))
        (self.content / "post/figure.png").write_bytes(data)
        (self.root / "static/post").mkdir()
        (self.root / "static/post/site.css").write_text("p {}")
        self.build()
        self.assertEqual((self.public / "post/figure.png").read_bytes(), data)
        self.assertTrue((self.public / "post/site.css").is_file())

    @unittest.skipUnless(os.name == "posix", "requires a POSIX shell")
    def test_preview_stops_after_build_error(self):
        script = self.root / "main.sh"
        shutil.copyfile(Path(__file__).resolve().parents[1] / "main.sh", script)
        fake = self.root / "python"
        fake.write_text('#!/bin/sh\necho "$@" >> calls\nexit 2\n')
        fake.chmod(0o755)
        result = subprocess.run(
            ["sh", script], cwd=self.src, env={**os.environ, "PYTHON": str(fake)},
            timeout=5,
        )
        self.assertEqual(result.returncode, 2)
        self.assertEqual((self.root / "calls").read_text().splitlines(), ["src/main.py"])

    def test_escape_heading_and_title_once(self):
        (self.content / "index.md").write_text("# 2 < 3 & 4 {{ Content }}")
        self.build()
        text = "2 &lt; 3 &amp; 4 {{ Content }}"
        self.assertEqual((self.public / "index.html").read_text(),
                         f"<title>{text}</title><div><h1>{text}</h1></div>")

    def test_pages_without_h1(self):
        cases = {"index": "Home", "post/index": "Post", "user-guide": "User Guide"}
        for path in cases:
            (self.content / f"{path}.md").write_text("## Section")
        self.build()
        for path, title in cases.items():
            html = (self.public / f"{path}.html").read_text()
            self.assertIn(f"<title>{title}</title>", html)
