"""Redraws the pictures on my GitHub profile from public GitHub data.

    GITHUB_TOKEN=... python redraw.py output

Needs nothing outside the Python standard library.
"""

import os
import pathlib
import re
import sys
import xml.etree.ElementTree as ElementTree

from art import cipher, data, gauges, lock, penguins, stack

ALLOWED = {"svg", "title", "desc", "style", "defs", "g", "path", "rect", "circle", "use", "clipPath",
           "linearGradient", "radialGradient", "stop"}


def check(name, picture):
    """Refuse a picture that is broken, or that could run or load anything."""
    for element in ElementTree.fromstring(picture).iter():
        tag = element.tag.rpartition("}")[2]
        if tag not in ALLOWED:
            raise ValueError(f"{name}: <{tag}> is not allowed")
        for key, value in element.attrib.items():
            key = key.rpartition("}")[2]
            if key.startswith("on"):
                raise ValueError(f"{name}: {key} is not allowed")
            if key == "href" and not value.startswith("#") or value.count("url(") != value.count("url(#"):
                raise ValueError(f"{name}: {key} points outside the picture")
        if tag == "style":
            if "url(" in element.text or "@import" in element.text:
                raise ValueError(f"{name}: the style loads something")
            movements = re.findall(r"@keyframes (\w+)", element.text)
            if len(movements) != len(set(movements)):
                raise ValueError(f"{name}: two movements share a name")


def main():
    folder = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "output")
    numbers = data.collect(os.environ["GITHUB_TOKEN"])
    pictures = {f"{drawing.__name__.rpartition('.')[2]}{suffix}.svg": drawing.draw(numbers, narrow)
                for drawing in (lock, stack, cipher, gauges, penguins) for suffix, narrow in (("", False), ("-narrow", True))}
    for name, picture in pictures.items():  # all of them, before anything is written
        check(name, picture)
    folder.mkdir(parents=True, exist_ok=True)
    for name, picture in pictures.items():
        (folder / name).write_text(picture, encoding="utf-8", newline="\n")
        print(f"{name}: {len(picture) // 1024} KB")


if __name__ == "__main__":
    main()
