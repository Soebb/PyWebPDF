import pytest

from pyppdf import InvalidInputError, save_pdf


@pytest.mark.asyncio
async def test_requires_input():
    with pytest.raises(InvalidInputError):
        await save_pdf()


@pytest.mark.asyncio
async def test_renders_html():
    result = await save_pdf(html="<html><body><h1>pyppdf test</h1></body></html>")
    assert result.startswith(b"%PDF-")
