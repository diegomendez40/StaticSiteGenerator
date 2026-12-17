from html import escape


class HTMLNode:

    def __init__(self, tag_str=None, value_str=None, children=None, props=None):
        self.tag = tag_str                              # A string representing the HTML tag name (e.g. "p", "a", "h1", etc.)
        self.value = value_str                          # A string representing the value of the HTML tag (e.g. the text inside a paragraph)
        self.children = children                        # A list of HTMLNode objects representing the children of this node
        self.props = props if props is not None else {} # A dictionary of key-value pairs representing the attributes of the HTML tag. For example, a link (<a> tag) might have {"href": "https://www.google.com"}

    def to_html(self):
        raise NotImplementedError
    
    def props_to_html(self):
        return "".join(
            f' {name}="{escape(str(value), quote=True)}"'
            for name, value in self.props.items()
        )

    def __eq__(self, node):
        if not isinstance(node, HTMLNode):
            return NotImplemented
        return (
            self.tag == node.tag
            and self.value == node.value
            and self.children == node.children
            and self.props == node.props
        )

    def __repr__(self):
        str = f"Tag:{self.tag}, Value:{self.value}\n"
        if self.children == None:
            str += "No children\n"
        else:
            for child in self.children:
                str=f"* Child: {child}\n"
            str += self.props_to_html()
        return str
    
class LeafNode(HTMLNode):                   # An HTMLNode with no children

    def __init__(self, tag_str=None, value_str=None, props=None):
        super().__init__(tag_str, value_str, None, props)

    def to_html(self):
        if self.value == None:
            raise ValueError("All LeafNodes require a value")
        text = escape(self.value, quote=False)
        if self.tag == "img":
            return f"<img{self.props_to_html()}>"
        if not self.tag:
            return text
        return f"<{self.tag}{self.props_to_html()}>{text}</{self.tag}>"
    
class ParentNode(HTMLNode):                  # An HTMLNode with children

    def __init__(self, tag_str, children, props=None):
        super().__init__(tag_str, None, children, props)

    def to_html(self):
        if self.tag == None:
            raise ValueError("All ParentNodes require a tag")
        if self.children == None or self.children == {}:
            raise ValueError("All ParentNodes require children")
        html = f"<{self.tag}{self.props_to_html()}>"
        for node in self.children:
            html += node.to_html()
        html += f"</{self.tag}>"
        return html
