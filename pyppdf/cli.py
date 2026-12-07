"""Command-line interface for pyppdf."""

from __future__ import annotations

import argparse
import asyncio
import base64
import sys

from .core import save_pdf


def main() -> None:
    parser = argparse.ArgumentParser(description="Convert a webpage or HTML input to PDF.")
    parser.add_argument("page", nargs="?", help="HTTP(S) URL or local HTML file")
    parser.add_argument("-o", "--out", help="Output PDF path; omit to write base64 to stdout")
    parser.add_argument("--wait-until", choices=["load", "domcontentloaded", "networkidle", "commit"], default="networkidle")
    parser.add_argument("--timeout", type=float, default=60.0, help="Navigation timeout in seconds")
    args = parser.parse_args()

    html = None
    if args.page is None:
        html = sys.stdin.read()
        if not html:
            parser.error("Provide a URL/file or pipe HTML through stdin.")

    pdf = asyncio.run(
        save_pdf(
            output_file=args.out,
            url=args.page,
            html=html,
            navigation_options={"wait_until": args.wait_until},
            timeout=args.timeout,
        )
    )
    if not args.out:
        sys.stdout.write(base64.b64encode(pdf).decode("ascii"))


if __name__ == "__main__":
    main()
