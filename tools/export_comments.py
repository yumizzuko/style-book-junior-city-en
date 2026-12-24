#!/usr/bin/env python3
"""Decode the 13 commentNN.csv message banks into a translation-friendly table.

The files are Shift-JIS CSVs. Every file holds dozens of rows of 5 quoted
fields; each field is one canned message. Line breaks inside a message are
CRLF or LF, and a message can end with the marker character 片 (a page break
for the 5-line message window).

Writes extracted_text/comments/ :
    commentNN.csv  (byte-identical copies of the retail originals)
    messages.csv   one row per message: file,index,lines,text
"""
import csv
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "extracted", "files")
ORIG = os.path.join(ROOT, "extracted_text", "translations", "original")
OUT = os.path.join(ROOT, "extracted_text", "comments")


def main():
    os.makedirs(OUT, exist_ok=True)
    total = 0
    rows = []
    for n in range(13):
        name = f"comment{n:02d}.csv"
        src = os.path.join(ORIG, name)
        if not os.path.exists(src):
            src = os.path.join(SRC, name)
        shutil.copy2(src, os.path.join(OUT, name))
        count = 0
        with open(src, encoding="shift_jis", newline="") as f:
            for record in csv.reader(f):
                for field in record:
                    text = field.replace("\r\n", "\n").strip()
                    rows.append((name, count, text.count("\n") + 1, text))
                    count += 1
        total += count
        print(f"{name}: {count} messages")

    with open(os.path.join(OUT, "messages.csv"), "w", encoding="utf-8",
              newline="") as f:
        w = csv.writer(f)
        w.writerow(["file", "index", "lines", "text"])
        for file, i, lines, text in rows:
            w.writerow([file, i, lines, text.replace("\n", "\\n")])
    print(f"total: {total} messages")
    return 0


if __name__ == "__main__":
    sys.exit(main())
