"""Async webpage and HTML to PDF conversion powered by Playwright."""
from __future__ import annotations

import asyncio
import subprocess
import sys
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from playwright.async_api import (
    Browser,
    Error as PlaywrightError,
    TimeoutError as PlaywrightTimeoutError,
    async_playwright,
)


class PyWebPDFError(Exception):
    """Base exception raised by PyWebPDF."""


class InvalidInputError(PyWebPDFError, ValueError):
    """Raised when neither a valid URL nor HTML is supplied."""


DEFAULT_PDF_OPTIONS: dict[str, Any] = {
    "format": "A4",
    "print_background": True,
    "margin": {"top": "12mm", "right": "12mm", "bottom": "12mm", "left": "12mm"},
}
DEFAULT_NAVIGATION_OPTIONS: dict[str, Any] = {"wait_until": "networkidle", "timeout": 60_000}


def _chromium_install_command(platform: str | None = None) -> list[str]:
    """Build the platform-appropriate Playwright Chromium installation command."""
    current_platform = platform or sys.platform
    command = [sys.executable, "-m", "playwright", "install"]
    # Playwright's OS package dependency installer is Linux-specific.
    if current_platform.startswith("linux"):
        command.extend(["--with-deps", "chromium"])
    else:
        command.append("chromium")
    return command


def _install_chromium() -> None:
    """Install Chromium only when the Playwright-managed browser is missing."""
    subprocess.run(_chromium_install_command(), check=True)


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
    *,
    pdf_options: dict[str, Any] | None = None,
    navigation_options: dict[str, Any] | None = None,
    launch_options: dict[str, Any] | None = None,
    timeout: float | None = None,
) -> bytes:
    """Render a URL or HTML string to PDF and return its bytes.

    If output_file is provided, the PDF is also written to that path.
    Chromium is installed automatically on first use when it is missing.
    """
    if not url and html is None:
        raise InvalidInputError("Provide either url or html.")
    if url and html is not None:
        raise InvalidInputError("Provide either url or html, not both.")
    pdf_config = {**DEFAULT_PDF_OPTIONS, **(pdf_options or {})}
    nav_config = {**DEFAULT_NAVIGATION_OPTIONS, **(navigation_options or {})}
    if timeout is not None:
        nav_config["timeout"] = int(timeout * 1000)
    browser_config = dict(launch_options or {})
    browser_config.setdefault("args", ["--no-sandbox", "--disable-setuid-sandbox"])
    target_url: str | None = None
    if url:
        if "://" not in url:
            candidate = Path(url).expanduser()
            target_url = candidate.resolve().as_uri() if candidate.is_file() else _normalise_url(url)
        else:
            target_url = _normalise_url(url)
    destination = Path(output_file).expanduser() if output_file else None
    if destination:
        destination = destination.resolve()
        destination.parent.mkdir(parents=True, exist_ok=True)

    async with async_playwright() as playwright:
        # Playwright pins a specific Chromium build. Check its exact executable
        # rather than relying on a system-installed Chrome/Chromium.
        if not Path(playwright.chromium.executable_path).is_file():
            try:
                # The browser download can take time; keep the event loop responsive.
                await asyncio.to_thread(_install_chromium)
            except (OSError, subprocess.CalledProcessError) as exc:
                raise PyWebPDFError(
                    "Could not install Playwright Chromium automatically. "
                    "On Linux, rerun with sufficient privileges to install system dependencies."
                ) from exc

        browser: Browser | None = None
        try:
            browser = await playwright.chromium.launch(headless=True, **browser_config)
            page = await browser.new_page()
            if target_url:
                await page.goto(target_url, **nav_config)
            else:
                await page.set_content(html or "", wait_until="load")
            pdf_bytes = await page.pdf(**pdf_config)
            if not pdf_bytes:
                raise PyWebPDFError("Chromium returned an empty PDF.")
            if destination:
                destination.write_bytes(pdf_bytes)
            return pdf_bytes
        except PlaywrightTimeoutError as exc:
            raise PyWebPDFError(f"Timed out while rendering the page: {exc}") from exc
        except PlaywrightError as exc:
            raise PyWebPDFError(f"Playwright failed to render the page: {exc}") from exc
        finally:
            if browser is not None:
                await browser.close()
