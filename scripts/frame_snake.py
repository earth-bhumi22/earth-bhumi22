"""Gives the contribution snake the same navy card background as the other cards."""
import re
import sys

from lib import NAVY_DEEP, NAVY_LINE

path = sys.argv[1]
s = open(path, encoding="utf-8").read()
if "data-framed" not in s:
    vb = re.search(r'viewBox="([-\d.]+) ([-\d.]+) ([\d.]+) ([\d.]+)"', s)
    x, y, w, h = map(float, vb.groups())
    pad = 10
    rect = (f'<rect data-framed="1" x="{x - pad}" y="{y - pad}" width="{w + 2 * pad}" height="{h + 2 * pad}" '
            f'rx="16" fill="{NAVY_DEEP}" stroke="{NAVY_LINE}" stroke-width="1.5"/>')
    s = s.replace(vb.group(0), f'viewBox="{x - pad} {y - pad} {w + 2 * pad} {h + 2 * pad}"', 1)
    tag = re.search(r"<svg[^>]*>", s).group(0)
    new = re.sub(r'\swidth="[\d.]+"', f' width="{w + 2 * pad:g}"', tag)
    new = re.sub(r'\sheight="[\d.]+"', f' height="{h + 2 * pad:g}"', new)
    s = s.replace(tag, new, 1)
    s = re.sub(r"(<svg[^>]*>)", r"\1" + rect, s, count=1)
    open(path, "w", encoding="utf-8").write(s)
print("snake framed")
