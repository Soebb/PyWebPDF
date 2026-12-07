"""Async webpage and HTML to PDF conversion powered by Playwright."""

from __future__ import annotations

from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from playwright.async_api import (
    Browser,
    Error as PlaywrightError,
    TimeoutError as PlaywrightTimeoutError,
    async_playwright,
)


class PyppdfError(Exception):
    """Base exception raised by pyppdf."""


class InvalidInputError(PyppdfError, ValueError):
    """Raised when neither a valid URL nor HTML is supplied."""


DEFAULT_PDF_OPTIONS: dict[str, Any] = {
    "format": "A4",
    "print_background": True,
    "margin": {"top": "12mm", "right": "12mm", "bottom": "12mm", "left": "12mm"},
}
DEFAULT_NAVIGATION_OPTIONS: dict[str, Any] = {
    "wait_until": "networkidle",
    "timeout": 60_000,
}


def _normalise_url(url: str) -> str:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https", "file"}:
        raise InvalidInputError("URL must use http://, https://, or be a local file path.")
    if parsed.scheme in {"http", "https"} and not parsed.hostname:
        raise InvalidInputError("URL must include a hostname.")
    return url


async def save_pdf(
    output_file: str | Path | None = None,
    url: str | None = None,
    html: str | None = None,
    args_dict: dict[str, Any] | None = None,
    args_upd: dict[str, Any] | None = None,
    goto: str | None = None,
    dir_: str | Path | None = None,
    *,
    pdf_options: dict[str, Any] | None = None,
    navigation_options: dict[str, Any] | None = None,
    launch_options: dict[str, Any] | None = None,
    timeout: float | None = None,
) -> bytes:
    """Render a URL or HTML string to PDF and return the PDF bytes.

    The first seven parameters retain the historical positional layout.
    New code should prefer the explicit keyword-only options.
    """
    if not url and html is None:
        raise InvalidInputError("Provide either url or html.")
    if args_dict is not None and not isinstance(args_dict, dict):
        raise TypeError("args_dict must be a dictionary; string evaluation is no longer supported.")
    if args_upd is not None and not isinstance(args_upd, dict):
        raise TypeError("args_upd must be a dictionary; string evaluation is no longer supported.")

    legacy = dict(args_dict or {})
    if args_upd:
        legacy.update(args_upd)

    pdf_config = dict(DEFAULT_PDF_OPTIONS)
    legacy_pdf = dict(legacy.get("pdf") or {})
    if "printBackground" in legacy_pdf:
        legacy_pdf["print_background"] = legacy_pdf.pop("printBackground")
    pdf_config.update(legacy_pdf)
    pdf_config.update(pdf_options or {})

    nav_config = dict(DEFAULT_NAVIGATION_OPTIONS)
    legacy_goto = dict(legacy.get("goto") or {})
    if "waitUntil" in legacy_goto:
        legacy_goto["wait_until"] = legacy_goto.pop("waitUntil")
    nav_config.update(legacy_goto)
    nav_config.update(navigation_options or {})
    if timeout is not None:
        nav_config["timeout"] = int(timeout * 1000)

    browser_config = dict(launch_options or {})
    legacy_launch = legacy.get("launch") or {}
    if isinstance(legacy_launch, dict):
        browser_config.setdefault("args", legacy_launch.get("args", []))
    browser_config.setdefault("args", ["--no-sandbox", "--disable-setuid-sandbox"])

    target_url: str | None = None
    content = html
    if url:
        if "://" not in url:
            candidate = Path(url).expanduser()
            if candidate.is_file():
                target_url = candidate.resolve().as_uri()
            else:
                target_url = _normalise_url(url)
        else:
            target_url = _normalise_url(url)
        content = None
    elif goto not in (None, "setContent", "temp", "data-text-html"):
        raise InvalidInputError(f"Unsupported HTML navigation mode: {goto}")

    destination = Path(output_file).expanduser() if output_file else None
    if destination:
        destination = destination.resolve()
        destination.parent.mkdir(parents=True, exist_ok=True)
        pdf_config.setdefault("path", str(destination))

    async with async_playwright() as playwright:
        browser: Browser | None = None
        try:
            browser = await playwright.chromium.launch(headless=True, **browser_config)
            page = await browser.new_page()
            if target_url:
                await page.goto(target_url, **nav_config)
            else:
                await page.set_content(content or "", wait_until="load")
            pdf_bytes = await page.pdf(**pdf_config)
            if not pdf_bytes:
                raise PyppdfError("Chromium returned an empty PDF.")
            if destination:
                destination.write_bytes(pdf_bytes)
            return pdf_bytes
        except PlaywrightTimeoutError as exc:
            raise PyppdfError(f"Timed out while rendering the page: {exc}") from exc
        except PlaywrightError as exc:
            raise PyppdfError(f"Playwright failed to render the page: {exc}") from exc
        finally:
            if browser is not None:
                await browser.close()


async def main(
    args: dict[str, Any] | None = None,
    url: str | None = None,
    html: str | None = None,
    output_file: str | Path | None = None,
    goto: str | None = None,
    dir_: str | Path | None = None,
) -> bytes:
    """Compatibility wrapper for the historical async main() function."""
    return await save_pdf(
        output_file=output_file,
        url=url,
        html=html,
        args_dict=args,
        goto=goto,
        dir_=dir_,
    )
