#!/usr/bin/env python3
"""固定 draw.io 文档 SVG 的浅色配色；默认只检查，--fix 才修改。"""

import argparse
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET


COLOR = r"(?:#[0-9a-f]{3,8}|rgba?\([^()]*\)|[a-z]+)"
ADAPTIVE_COLOR = re.compile(
    rf"light-dark\(\s*({COLOR})\s*,\s*({COLOR})\s*\)", re.I
)
ROOT_TAG = re.compile(r"<svg\b[^>]*>")
STYLE = re.compile(r"\sstyle=([\"'])(.*?)\1", re.S)
LIGHT_CSS = (
    "background: #ffffff; background-color: #ffffff; color-scheme: light;"
)
BACKGROUND = (
    '<rect data-doc-background="true" x="0" y="0" '
    'width="100%" height="100%" fill="#ffffff"/>'
)


def normalize_style(match):
    """只修改样式属性，避免将图中文字中的 CSS 示例误当配色处理。"""
    css = ADAPTIVE_COLOR.sub(lambda color: color.group(1), match.group(2))
    if re.search(r"light-dark\s*\(|prefers-color-scheme", css, re.I):
        raise ValueError("包含未支持的主题配色表达式，请使用 Light 重新导出")
    quote = match.group(1)
    return f" style={quote}{css}{quote}"


def normalize(source):
    """仅固定导出配色和画布背景，不改变图形、文字或布局。"""
    root = ET.fromstring(source)
    if root.tag != "{http://www.w3.org/2000/svg}svg":
        raise ValueError("输入必须是使用 SVG 命名空间的普通 SVG")
    if any(node.tag.endswith("}style") for node in root.iter()):
        raise ValueError("仅支持 draw.io 的内联样式导出，请使用 Light 重新导出")
    result = STYLE.sub(normalize_style, source)
    tag = ROOT_TAG.search(result)
    if tag is None:
        raise ValueError("未找到 draw.io 导出的 <svg> 根节点")
    existing = STYLE.search(tag.group())
    declarations = existing.group(2).split(";") if existing else []
    retained = [item.strip() for item in declarations if item.strip() and
                item.split(":", 1)[0].strip().lower() not in
                {"background", "background-color", "color-scheme"}]
    css = "; ".join(retained) + ("; " if retained else "") + LIGHT_CSS
    if existing:
        fixed_tag = STYLE.sub(lambda match: f' style="{css}"', tag.group())
    else:
        fixed_tag = tag.group()[:-1] + f' style="{css}">'
    result = result[:tag.start()] + fixed_tag + result[tag.end():]
    # 已有铺满画布的白底时复用，避免重复添加背景矩形。
    children = (node for node in root if not node.tag.endswith("}defs"))
    first = next(children, None)
    has_background = first is not None and all(
        first.get(key) == value
        for key, value in {
            "width": "100%", "height": "100%", "fill": "#ffffff"
        }.items()
    ) and first.tag == "{http://www.w3.org/2000/svg}rect" and all(
        first.get(key, "0") == "0" for key in ("x", "y")
    )
    if not has_background:
        insert_at = tag.start() + len(fixed_tag)
        result = result[:insert_at] + BACKGROUND + result[insert_at:]
    ET.fromstring(result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="检查，不写文件")
    mode.add_argument("--fix", action="store_true", help="固定为浅色白底")
    parser.add_argument("files", nargs="+", type=Path)
    args = parser.parse_args()
    failed = False
    for path in args.files:
        try:
            if path.suffix != ".svg" or path.name.endswith(".drawio.svg"):
                raise ValueError("仅处理普通 .svg；可编辑源文件请使用 draw.io MCP")
            source = path.read_text(encoding="utf-8")
            result = normalize(source)
            if result == source:
                print(f"OK {path}")
            elif args.fix:
                path.write_text(result, encoding="utf-8")
                print(f"FIXED {path}")
            else:
                failed = True
                print(f"FAIL {path}: 需固定浅色白底，请运行 --fix", file=sys.stderr)
        except (OSError, ValueError, ET.ParseError) as error:
            failed = True
            print(f"FAIL {path}: {error}", file=sys.stderr)
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
