# PyWebPDF

[![Tests](https://github.com/Soebb/PyWebPDF/actions/workflows/tests.yml/badge.svg)](https://github.com/Soebb/PyWebPDF/actions/workflows/tests.yml)

A small asynchronous Python library and CLI for converting webpages or HTML into PDF using **Playwright and Chromium**.

## Requirements
- Python 3.10+
- Playwright (installed automatically as a package dependency)

## Installation
Install PyWebPDF:
```bash
python -m pip install "git+https://github.com/Soebb/PyWebPDF.git@main"
```

**Chromium is installed automatically the first time the library renders a PDF**, if the matching Playwright browser executable is not already present.

- **Linux:** PyWebPDF runs `python -m playwright install --with-deps chromium`, which also installs the required operating-system packages. Installing system packages may require root/sudo privileges.
- **Windows:** PyWebPDF runs `python -m playwright install chromium`. The `--with-deps` option is Linux-specific; Windows does not need Playwright to install Linux system packages.

If Chromium is already installed in Playwright's browser cache, the installation command is skipped. Playwright also avoids downloading an already-present matching browser revision.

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
Chromium is checked and installed automatically when the CLI performs its first conversion. Without `--out`, the CLI writes base64-encoded PDF bytes to stdout.

## API notes
- `save_pdf` is asynchronous; call it with `await`.
- `pdf_options`, `navigation_options`, and `launch_options` dictionaries configure Chromium.
- The function returns generated PDF bytes and optionally writes them to `output_file`.

## Development
```bash
python -m pip install -e ".[test]"
pytest
```

The test suite installs Chromium through the same module-level first-use behavior.

## License
MIT
