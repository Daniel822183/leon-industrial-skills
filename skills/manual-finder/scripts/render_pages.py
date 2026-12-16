"""Render selected 1-based PDF pages locally with Poppler in a fresh folder."""
import argparse
from pathlib import Path
import shutil
import subprocess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("pages", nargs="+", type=int)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    binary = shutil.which("pdftoppm")
    if not binary:
        parser.error("pdftoppm not found. Use a PDF viewer or install Poppler.")
    if not args.pdf.is_file() or min(args.pages) < 1:
        parser.error("Provide an existing PDF and positive page numbers.")
    try:
        args.out.mkdir(exist_ok=False)
        for p in dict.fromkeys(args.pages):
            prefix = (args.out / f"page-{p}").resolve()
            subprocess.run([binary, "-png", "-scale-to", "3000", "-singlefile",
                            "-f", str(p), "-l", str(p), str(args.pdf.resolve()),
                            str(prefix)], check=True, timeout=90)
            image = prefix.with_suffix(".png")
            if not image.is_file() or not image.stat().st_size:
                parser.error(f"Page {p} missing. Check the PDF page count.")
            print(image)
    except (OSError, subprocess.SubprocessError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
