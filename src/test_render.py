import unittest

from mdblock import markdown_to_html_node


def render(markdown):
    return markdown_to_html_node(markdown).to_html()


class MarkdownRenderingTests(unittest.TestCase):
    def test_literal_fenced_code(self):
        code = "if a:\n    x = a * b"
        self.assertEqual(render(f"```python\n{code}\n```"),
                         f"<div><pre><code>{code}</code></pre></div>")

    def test_blank_lines_inside_code(self):
        self.assertEqual(
            render("Before\n```\na\n\nb\n```\nAfter"),
            "<div><p>Before</p><pre><code>a\n\nb</code></pre><p>After</p></div>",
        )
