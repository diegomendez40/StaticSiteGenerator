from htmlnode import LeafNode
from enum import Enum
import re


class TextType(Enum):
    TEXT = "text"
    BOLD = "bold"
    ITALIC = "italic"
    CODE = "code"
    LINK = "link"
    IMAGE = "image"


def extract_markdown_images(text):
    pattern = r"!\[(.*?)\]\((.*?)\)"
    matches = re.findall(pattern, text)
    return matches


def extract_markdown_links(text):
    pattern = r"(?<!\!)\[(.*?)\]\((.*?)\)"
    matches = re.findall(pattern, text)
    return matches


def _split_references(nodes, pattern, kind):
    result = []
    for node in nodes:
        if node.text_type != TextType.TEXT:
            result.append(node)
            continue
        start = 0
        for match in re.finditer(pattern, node.text):
            if match.start() > start:
                result.append(TextNode(node.text[start:match.start()], TextType.TEXT))
            result.append(TextNode(match[1], kind, match[2]))
            start = match.end()
        if start < len(node.text):
            result.append(TextNode(node.text[start:], TextType.TEXT))
    return result


def split_nodes_images(old_nodes):
    return _split_references(old_nodes, r"!\[(.*?)\]\((.*?)\)", TextType.IMAGE)


def split_nodes_links(old_nodes):
    return _split_references(old_nodes, r"(?<!!)\[(.*?)\]\((.*?)\)", TextType.LINK)


def split_nodes_delimiter(old_nodes, delimiter, text_type):
    marker = re.escape(delimiter)
    if delimiter == "*":
        marker = r"(?<!\*)\*(?!\*)"
    pattern = re.compile(marker + r"(.+?)" + marker, re.DOTALL)
    result = []
    for node in old_nodes:
        if node.text_type != TextType.TEXT:
            result.append(node)
            continue
        start = 0
        for match in pattern.finditer(node.text):
            if match.start() > start:
                result.append(TextNode(node.text[start:match.start()], TextType.TEXT))
            result.append(TextNode(match[1], text_type))
            start = match.end()
        if start < len(node.text):
            result.append(TextNode(node.text[start:], TextType.TEXT))
    return result


def textnode_to_html_node(text_node):
    # Eliminamos \n porque equivale a espacio en html
    unbroken_text = text_node.text.replace('\n', ' ')
    match text_node.text_type:
        case TextType.TEXT:
            return LeafNode(None, unbroken_text)
        case TextType.BOLD:
            return LeafNode("b", unbroken_text)
        case TextType.ITALIC:
            return LeafNode("i", unbroken_text)
        case TextType.CODE:
            return LeafNode("code", unbroken_text)
        case TextType.LINK:
            return LeafNode("a", unbroken_text, {"href": text_node.url})
        case TextType.IMAGE:
            return LeafNode("img", "", {"src": text_node.url, "alt": unbroken_text})
    raise Exception("Unsupported TextNode type")


def text_to_textnodes(text):
    nodes = [TextNode(text, TextType.TEXT)]
    nodes = split_nodes_delimiter(nodes, '`', TextType.CODE)
    nodes = split_nodes_images(nodes)
    nodes = split_nodes_links(nodes)
    nodes = split_nodes_delimiter(nodes, '**', TextType.BOLD)
    return split_nodes_delimiter(nodes, '*', TextType.ITALIC)


class TextNode:

    def __init__(self, text, text_type, url=None):
        self.text = text
        self.text_type = text_type
        self.url = url

    def __eq__(self, node):
        cond1 = self.text == node.text
        cond2 = self.text_type == node.text_type
        cond3 = self.url == node.url
        return (cond1 and cond2 and cond3)

    def __repr__(self):
        return f"TextNode({self.text}, {self.text_type}, {self.url})"
