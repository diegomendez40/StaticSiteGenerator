import unittest

from htmlnode import LeafNode, ParentNode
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

    def test_code_before_inline_formatting(self):
        self.assertEqual(render("`a * b [x](url)` and *c*"),
                         "<div><p><code>a * b [x](url)</code> and <i>c</i></p></div>")

    def test_unmatched_delimiters(self):
        for text in ("*open", "**open", "`open", "close*"):
            self.assertEqual(render(text), f"<div><p>{text}</p></div>")
        self.assertIn("<b>bold</b> *open", render("**bold** *open"))

    def test_escape_literal_code(self):
        self.assertIn("<code>&lt;b&gt;&amp;</code>", render("`<b>&`"))

    def test_container_and_link_attributes(self):
        child = LeafNode("a", "here", {"href": 'a?x="b"&c=2'})
        parent = ParentNode("div", [child], {"class": "one two"})
        self.assertEqual(parent.to_html(),
                         '<div class="one two"><a href="a?x=&quot;b&quot;&amp;c=2">here</a></div>')

    def test_image_alt_and_void_element(self):
        for alt in ("", "a & b"):
            expected = alt.replace("&", "&amp;")
            self.assertEqual(render(f"![{alt}](image.png)"),
                             f'<div><p><img src="image.png" alt="{expected}"></p></div>')

    def test_attributes_affect_equality(self):
        self.assertNotEqual(LeafNode("a", "go", {"href": "one"}),
                            LeafNode("a", "go", {"href": "two"}))
        self.assertNotEqual(LeafNode("b", "go"), None)
