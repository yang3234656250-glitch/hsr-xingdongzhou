"""独立图标的导入、导出与离线打包。仅用 Python 标准库。"""
import argparse
import base64
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REF = re.compile(r'"(assets/icons/(?:ch|lc|rel|trace)/[0-9]+\.svg)"')
DATA = re.compile(r'href="(data:image/(png|jpeg);base64,([^"]+))"')


def wrap(uri, w, h):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<image width="{w}" height="{h}" href="{uri}"/></svg>\n')


def inline(src, html):
    def embed(m):
        p = src.parent / m[1]
        svg = p.read_text(encoding="utf-8")
        data = DATA.search(svg)
        if data and svg.count('<') == 3:
            return '"' + data[1] + '"'
        return '"data:image/svg+xml;base64,' + base64.b64encode(p.read_bytes()).decode() + '"'
    return REF.sub(embed, html)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("op", choices=["export", "replace", "bundle"])
    parser.add_argument("path", type=Path, help="导出目录、替换图片或单文件输出路径")
    parser.add_argument("icon", nargs="?", help="例如 trace/0、ch/1001")
    a = parser.parse_args()
    src = ROOT / "index.html"
    html = src.read_text(encoding="utf-8")
    if a.op == "bundle":
        if a.path.resolve() == src:
            parser.error("请使用其他输出文件名")
        a.path.parent.mkdir(parents=True, exist_ok=True)
        a.path.write_text(inline(src, html), encoding="utf-8")
    elif a.op == "export":
        for name in set(REF.findall(html)):
            svg = (ROOT / name).read_text(encoding="utf-8")
            m = DATA.search(svg)
            out = a.path / Path(name).relative_to('assets/icons')
            out.parent.mkdir(parents=True, exist_ok=True)
            if m and svg.count('<') == 3:
                out.with_suffix('.' + m[2]).write_bytes(base64.b64decode(m[3], validate=True))
            else:
                out.write_text(svg, encoding="utf-8")
    else:
        name = f"assets/icons/{a.icon}.svg"
        if name not in REF.findall(html):
            parser.error("找不到图标，请核对分组和编号")
        data = a.path.read_bytes()
        fmt = "png" if data.startswith(b"\x89PNG\r\n\x1a\n") else "jpeg" if data.startswith(b"\xff\xd8\xff") else None
        if not fmt:
            parser.error("替换图片须为 PNG 或 JPEG")
        p = ROOT / name
        dims = re.search(r'width="(\d+)" height="(\d+)"', p.read_text(encoding="utf-8"))
        uri = "data:image/" + fmt + ";base64," + base64.b64encode(data).decode()
        p.write_text(wrap(uri, *dims.groups()), encoding="utf-8")


if __name__ == "__main__":
    main()
