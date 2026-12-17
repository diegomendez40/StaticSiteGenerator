from pathlib import Path
import os
import shutil
from textnode import (
    text_to_textnodes,
    textnode_to_html_node
)
from enum import Enum
from htmlnode import LeafNode, ParentNode
import re


class BlockType(Enum):
    PARA = "paragraph"
    HEAD = "heading"
    CODE = "code"
    QUOTE = "quote"
    UL = "unordered_list"
    OL = "ordered list"


def block_to_block_type(markdown):
    block = markdown.strip()
    if is_heading(block):
        return BlockType.HEAD
    elif is_code_block(block):
        return BlockType.CODE
    elif is_quote_block(block):
        return BlockType.QUOTE
    elif is_unordered_list(block):
        return BlockType.UL
    elif is_ordered_list(block):
        return BlockType.OL
    else:
        return BlockType.PARA

def create_mdblock(block):
    block_type = block_to_block_type(block)
    match block_type:
        case BlockType.CODE:
            return MDCode(block)
        case BlockType.HEAD:
            return MDHead(block)
        case BlockType.OL | BlockType.UL:
            return MDList(block)
        case _:
            return MDFlatBlock(block)


def extract_title(markdown):
    blocks = markdown_to_blocks(markdown)
    for block in blocks:
        if is_heading(block):
            if get_head_level(block) == 1:
                return remove_md_heading_hashes(block)
    return ""


def generate_page(from_path, template_path, dest_path):
        # 1. "Path does not exist" exceptions
    if not (os.path.exists(from_path)):
        raise Exception("Origin path does not exist")
    if not os.path.exists(template_path):
        raise Exception("Template path does not exist")
        # 2. HTML generation
    print(f"Generating page from {from_path} to {dest_path} using {template_path}")
    with open(from_path, 'r') as origin_file:
        markdown = origin_file.read()
    with open(template_path, 'r') as template_file:
        html_template = template_file.read()
    title = extract_title(markdown)
    generated_html = html_template.replace("{{ Title }}", title)
    content = markdown_to_html_node(markdown).to_html()
    generated_html = generated_html.replace("{{ Content }}", content)
        # 3. Generated page gets written
    target_dir = os.path.dirname(dest_path)
    if not os.path.exists(target_dir):
        print(f"Creating directory: {target_dir}")
        os.makedirs(target_dir)
    with open(dest_path, 'w') as generated_file:
        generated_file.write(generated_html)


def generate_pages_recursive(source_dir, template_path, target_dir):
    for source in sorted(Path(source_dir).iterdir()):
        target = Path(target_dir) / source.name
        if source.is_dir():
            target.mkdir(exist_ok=True)
            generate_pages_recursive(source, template_path, target)
        elif source.suffix == ".md":
            generate_page(source, template_path, target.with_suffix(".html"))
        else:
            shutil.copyfile(source, target)


def get_head_level(block):
    # Usar una expresión regular para encontrar el nivel del encabezado
    match = re.match(r'^\s*(#+)\s', block)
    if match:
        return len(match.group(1))
    else:
        return None  # Devuelve None si el bloque no es un encabezado válido


def get_html_tag(block_type):
    match block_type:
        case BlockType.PARA:
            return "p"
        case BlockType.HEAD:
            return "h"          # El nivel debe añadirse fuera de esta función: h1-h5
        case BlockType.CODE:
            return "code"
        case BlockType.QUOTE:
            return "blockquote"
        case BlockType.UL:
            return "ul", "li"
        case BlockType.OL:
            return "ol", "li"


def is_heading(block):
    return bool(re.match(r'^#{1,6} ', block))


def is_code_block(block):
    return block.startswith('```') and block.endswith('```')


def is_quote_block(block):
    return all(line.startswith('>') for line in block.split('\n'))


def is_unordered_list(block):
    return all(re.match(r'^[*-] ', line) for line in block.split('\n'))


def is_ordered_list(block):
    lines = block.split('\n')
    for i, line in enumerate(lines, start=1):
        if not re.match(r'^{idx}\. '.format(idx=i), line):
            return False
    return True


def markdown_to_blocks(markdown):
    blocks = []
    lines = []
    in_code = False

    def flush():
        if lines:
            blocks.append("\n".join(lines).strip())
            lines.clear()

    for line in markdown.splitlines():
        if in_code:
            lines.append(line)
            if line.strip() == "```":
                flush()
                in_code = False
        elif line.lstrip().startswith("```"):
            flush()
            lines.append(line)
            in_code = True
        elif line.strip():
            lines.append(line)
        else:
            flush()
    flush()
    return blocks


def markdown_to_html_node(markdown):
    blocks = markdown_to_blocks(markdown)
    html_children_nodes = [create_mdblock(block).to_html_node() for block in blocks]
    html_parent_node = ParentNode("div", html_children_nodes)
    return html_parent_node


def mdstrip(block, block_type):
    match block_type:
        case BlockType.PARA:
            clean_block = block
            return clean_block
        case BlockType.HEAD:
            clean_block = remove_md_heading_hashes(block)
            return clean_block
        case BlockType.CODE:
            clean_block = remove_md_code_prefix(block)
            return clean_block
        case BlockType.QUOTE:
            clean_block = remove_md_quote_prefix(block)
            return clean_block
        case BlockType.UL:
            item_list = remove_md_unordered_list_prefix(block)
            return item_list
        case BlockType.OL:
            item_list = remove_md_ordered_list_prefix(block)
            return item_list


def remove_md_heading_hashes(heading):
    # Usa una expresión regular para quitar entre 1 y 6 almohadillas al principio del heading
    return re.sub(r'^#{1,6}\s*', '', heading)


def remove_md_code_prefix(code):
    return "\n".join(code.splitlines()[1:-1])


def remove_md_quote_prefix(quote):
    # Quitar el símbolo de cita (>) al principio de cada línea en el bloque de texto
    return re.sub(r'^\s*> ?', '', quote, flags=re.MULTILINE)


def remove_md_unordered_list_prefix(ulist):
    # Dividir el bloque en líneas
    items = ulist.splitlines()
    
    # Procesar cada línea para quitar el guión o asterisco
    cleaned_items = [re.sub(r'^\s*[-*]\s+', '', item) for item in items]
    
    return cleaned_items


def remove_md_ordered_list_prefix(olist):
    # Dividir el bloque en líneas
    items = olist.splitlines()
    
    # Procesar cada línea para quitar el número seguido de un punto
    cleaned_items = [re.sub(r'^\s*\d+\.\s+', '', item) for item in items]
    
    return cleaned_items


class MDBlock:  # Markdown Block

    def __init__(self, block):
        # Check for empty blocks
        if block is None or block == "":
            raise Exception("Invalid text block: empty or none")
        self.type = block_to_block_type(block)
        self.nodes = []

    def __eq__(self, block):
        cond1 = self.type == block.type
        cond2 = self.nodes == block.nodes
        return (cond1 and cond2)

    def __repr__(self):
        str = f"Type:{self.type}\n"
        if self.nodes == None:
            str += "No children\n"
        else:
            str += f"Nodes:{len(self.nodes)}"
            for node in self.children:
                str = f"* Node: {node}\n"
        return str

    def to_html_node(self):
        raise NotImplementedError
                
    
class MDList(MDBlock):
    def __init__(self, block):
        super().__init__(block)
        item_list = mdstrip(block, self.type)
        for item in item_list:
            item_nodes = text_to_textnodes(item)     
            self.nodes.append(item_nodes)                  # self.nodes is a list of lists!

    def to_html_node(self):
        html_tags = get_html_tag(self.type)
        children = []
        for list_item in self.nodes:
            item_nodes = [textnode_to_html_node(node) for node in list_item]
            html_item = ParentNode(html_tags[1], item_nodes)
            children.append(html_item)
        return ParentNode(html_tags[0], children)


class MDCode(MDBlock):
    def __init__(self, block):
        super().__init__(block)
        self.nodes = [LeafNode("code", remove_md_code_prefix(block))]

    def to_html_node(self):
        return ParentNode("pre", self.nodes)


class MDFlatBlock(MDBlock):
    def __init__(self, block):
        super().__init__(block)
        clean_block = mdstrip(block, self.type)
        self.nodes = text_to_textnodes(clean_block)

    def to_html_node(self):
        html_tag = get_html_tag(self.type)
        children = [textnode_to_html_node(node) for node in self.nodes]
        return ParentNode(html_tag, children)


class MDHead(MDBlock):
    def __init__(self, block):
        super().__init__(block)
        self.head_level = get_head_level(block)
        clean_block = mdstrip(block, self.type)
        self.nodes = text_to_textnodes(clean_block)

    def to_html_node(self):
        html_tag = get_html_tag(self.type) + str(self.head_level)
        children = [textnode_to_html_node(node) for node in self.nodes]
        return ParentNode(html_tag, children)
