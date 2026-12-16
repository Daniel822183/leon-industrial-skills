#!/usr/bin/env python3
"""Locate candidate manual pages locally. Never infer model applicability."""
import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess


def split_pages(text):
    pages = text.split("\f")
    if len(pages) > 1 and not pages[-1].strip():
        pages.pop()  # A final form feed terminates the last physical page.
    return pages


def pdf_pages(path):
    executable = shutil.which("pdftotext")
    if executable:
        proc = subprocess.run(
            [executable, "-layout", "-enc", "UTF-8", str(path.resolve()), "-"],
            capture_output=True, timeout=120,
        )
        if proc.returncode:
            raise ValueError("PDF 读取失败，请检查加密或损坏情况。")
        return split_pages(proc.stdout.decode("utf-8"))

    try:
        from pypdf import PdfReader
    except ImportError:
        try:
            import pymupdf
        except ImportError:
            raise ValueError("读取 PDF 需要 pdftotext、pypdf 或 PyMuPDF。可改用分页 TXT。") from None
        with pymupdf.open(str(path)) as document:
            return [page.get_text() for page in document]
    return [page.extract_text() or "" for page in PdfReader(str(path)).pages]


def read_pages(path):
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        try:
            return pdf_pages(path)
        except (ValueError, OSError):
            raise
        except Exception as exc:  # PDF libraries have different parser exceptions.
            raise ValueError(f"PDF 提取失败（{type(exc).__name__}）。") from exc
    if suffix == ".txt":
        return split_pages(path.read_text(encoding="utf-8-sig"))
    if suffix == ".json":
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        pages = data.get("pages") if isinstance(data, dict) else None
        if isinstance(pages, list) and pages and all(isinstance(p, str) for p in pages):
            return pages
        raise ValueError("JSON 需含非空的 pages 字符串数组。")
    raise ValueError("仅支持 PDF、TXT 或含 pages 的 JSON。")


def model_regex(model):
    # Chinese prose may touch a model. Block attached series/variant characters.
    letter = r"[A-Za-z0-9Ａ-Ｚａ-ｚ０-９]"
    part = r"[A-Za-z0-9Ａ-Ｚａ-ｚ０-９_+＋/／‐‑‒–—−－-]"
    return re.compile(
        rf"(?<!{part})(?<!{letter}[.．]){re.escape(model)}(?!{part}|[.．]{letter})"
    )


def snippet(text, match):
    return text[max(0, match.start() - 44):match.end() + 64].strip()


def search(pages, model, keywords, neighbors, include_neighbors=False):
    pattern = model_regex(model)
    anchors = {i: m for i, page in enumerate(pages) if (m := pattern.search(page))}
    results = []
    for i, page in enumerate(pages):
        near = [j + 1 for j in range(max(0, i - neighbors), min(len(pages), i + neighbors + 1))
                if j in anchors]
        if not near:
            continue
        hits = {word: m for word in keywords
                if (m := re.search(re.escape(word), page, re.IGNORECASE))}
        if i not in anchors and not hits and not include_neighbors:
            continue
        matches = ([anchors[i]] if i in anchors else []) + list(hits.values())
        results.append({
            "page": i + 1,
            "model_hit": i in anchors,
            "model_pages": near,
            "keywords": list(hits),
            "snippets": list(dict.fromkeys(snippet(page, m) for m in matches)),
        })
    return {
        "model": model, "page_count": len(pages),
        "no_text_pages": [i + 1 for i, p in enumerate(pages) if not p.strip()],
        "results": results,
        "notice": "候选页按文件顺序从 1 计数。邻页内容未确认适用，请核对原页、表头和脚注。",
    }


def show(report):
    print(f"{report['model']}  |  共 {report['page_count']} 页")
    print(report["notice"])
    if report["no_text_pages"]:
        print("无可提取文字，请核对原图或先做 OCR。页码", report["no_text_pages"])
    if not report["results"]:
        print("未找到完整型号。请检查拼写、断行或扫描图。")
    for row in report["results"]:
        anchors = "、".join(map(str, row["model_pages"]))
        label = "型号命中" if row["model_hit"] else f"仅邻页，型号见第 {anchors} 页"
        if not row["snippets"]:
            label += "，无文本命中，仅供看图"
        print(f"第 {row['page']} 页  {label}  {'、'.join(row['keywords'])}")
        for fragment in row["snippets"]:
            print("  " + fragment.replace("\n", "\n  "))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--model", required=True, help="按大小写精确匹配的完整型号")
    parser.add_argument("--keyword", action="append", default=[], help="可重复，任意一个命中即可")
    parser.add_argument("--neighbors", type=int, default=1, help="前后检查页数，默认 1")
    parser.add_argument("--include-neighbors", action="store_true", help="列出范围内的所有邻页，含无文本命中的图页")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    model = args.model.strip()
    words = [word.strip() for word in args.keyword]
    if not model or not all(words) or args.neighbors < 0:
        parser.error("型号与关键词不得为空，邻页数须非负。")
    try:
        report = search(read_pages(args.file), model, words, args.neighbors, args.include_neighbors)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        show(report)


if __name__ == "__main__":
    main()
