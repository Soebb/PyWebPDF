import pytest

from pywebpdf import InvalidInputError, save_pdf
from pywebpdf.core import _chromium_install_command


@pytest.mark.parametrize(
    ("platform", "expected_tail"),
    [
        ("linux", ["install", "--with-deps", "chromium"]),
        ("win32", ["install", "chromium"]),
    ],
)
def test_chromium_install_command_is_platform_aware(platform, expected_tail):
    command = _chromium_install_command(platform)
    assert command[1:3] == ["-m", "playwright"]
    assert command[3:] == expected_tail


@pytest.mark.asyncio
async def test_requires_input():
    with pytest.raises(InvalidInputError):
        await save_pdf()


@pytest.mark.asyncio
async def test_rejects_both_inputs():
    with pytest.raises(InvalidInputError):
        await save_pdf(url="https://example.com", html="<h1>test</h1>")


@pytest.mark.asyncio
async def test_renders_html():
    result = await save_pdf(html="<html><body><h1>PyWebPDF test</h1></body></html>")
    assert result.startswith(b"%PDF-")
