"""YAML and Markdown, with the place of everything in them."""

import re
from typing import Any

import yaml

FENCE = re.compile(r"[\s>]*(?:[-*+] |\d+[.)] )?(`{3,}|~{3,})(.*)")


class Text(str):
    """A text in a YAML file, which knows where it stands."""

    line = 0
    column = 0


def parse_yaml(text: str) -> Any:
    """What a YAML or JSON file says. Every key and value in it is a Text, also a number."""

    def convert(node: yaml.Node | None) -> Any:
        if isinstance(node, yaml.MappingNode):
            return {convert(key): convert(value) for key, value in node.value}
        if isinstance(node, yaml.SequenceNode):
            return [convert(each) for each in node.value]
        found = Text(node.value if node else "")
        if node:
            found.line, found.column = node.start_mark.line + 1, node.start_mark.column + 1
        return found

    return convert(yaml.compose(text, Loader=yaml.CSafeLoader))


def prose(text: str) -> list[str]:
    """The lines of a Markdown document. Those of a code block are empty."""
    lines, fence = [], ""
    for line in text.split("\n"):
        mark = FENCE.match(line)
        if fence:
            if mark and mark[1].startswith(fence) and not mark[2].strip():
                fence = ""
            line = ""
        elif mark:
            fence, line = mark[1], ""
        lines.append(line)
    return lines


def place(text: str, offset: int) -> tuple[int, int]:
    """The line and the column of a character, both counted from 1."""
    return text.count("\n", 0, offset) + 1, offset - text.rfind("\n", 0, offset)
