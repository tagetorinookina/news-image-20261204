#!/usr/bin/env python3
"""Entry point: copy the pre-rendered entry image to /output/entry.png.

The image itself is drawn by generate_image.py (kept in this repo);
main.py only places the finished PNG where the harness expects it.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "image.png")
OUT_DIR = "/output"
OUT = os.path.join(OUT_DIR, "entry.png")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    shutil.copyfile(SRC, OUT)
    print(f"wrote {OUT} ({os.path.getsize(OUT)} bytes)")


if __name__ == "__main__":
    main()
