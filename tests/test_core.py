import pytest
from pywebpdf import InvalidInputError, save_pdf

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
