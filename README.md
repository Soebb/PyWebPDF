# PyWebPDF

[![Tests](https://github.com/Soebb/PyWebPDF/actions/workflows/tests.yml/badge.svg)](https://github.com/Soebb/PyWebPDF/actions/workflows/tests.yml)

A small asynchronous Python library and CLI for converting webpages or HTML into PDF using **Playwright and Chromium**.

## Requirements
- Python 3.10+
- Playwright
- Chromium installed for Playwright

## Installation
```bash
python -m pip install "git+https://github.com/Soebb/PyWebPDF.git@modernize-playwright"
python -m playwright install chromium
```

On Linux servers, install the browser's system dependencies too:
```bash
python -m playwright install --with-deps chromium
```

## Python API
```python
import asyncio
from pywebpdf import save_pdf

async def main():
    pdf_bytes = await save_pdf(
        url="https://example.com",
        output_file="example.pdf",
        pdf_options={"format": "A4", "print_background": True},
    )
    print(f"Created {len(pdf_bytes)} bytes")

asyncio.run(main())
```

HTML strings are supported too:
```python
pdf_bytes = await save_pdf(html="<h1>Hello, PDF</h1>")
```
The function returns PDF bytes whether or not `output_file` is supplied.

## CLI
```bash
pywebpdf https://example.com --out example.pdf
echo '<h1>Hello</h1>' | pywebpdf --out hello.pdf
```
Without `--out`, the CLI writes base64-encoded PDF bytes to stdout.

## API notes
- `save_pdf` is asynchronous; call it with `await`.
- `pdf_options`, `navigation_options`, and `launch_options` dictionaries configure Chromium.
- The function returns generated PDF bytes and optionally writes them to `output_file`.

## Development
```bash
python -m pip install -e ".[test]"
python -m playwright install chromium
pytest
```

## License
MIT
