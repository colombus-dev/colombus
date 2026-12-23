import asyncio

import httpx
import pytest

from app.exceptions import InvalidNotebookException, NotebookParserUnavailableException
from app.models.parser import ParserFunction
from app.service.notebook import (
    NotebookCellIterator,
    parse_source_code,
    read_source_code,
)

notebook_example_path = "tests/ressources/notebook_example.ipynb"


def test_notebookCellIterator():
    with open(notebook_example_path) as notebook_file:
        file_content = notebook_file.read()
        source_code = "\n".join(c["source"] for c in NotebookCellIterator(file_content))

    print(source_code)

    assert source_code[:14] == "def f(x: int):"
    assert source_code[15:30] == "    return x**2"
    assert source_code[30:32] == "\n\n"
    assert source_code[32:46] == "def g(x: int):"
    assert source_code[47:64] == "    return f(x)+3"
    assert source_code[-39:-20] == 'print("f(5)=",f(5))'
    assert source_code[-19:] == 'print("g(5)=",g(5))'


def test_read_source_code_returns_the_code_of_a_valid_notebook():
    with open(notebook_example_path, "rb") as notebook_file:
        assert read_source_code(notebook_file.read()).startswith("def f(x: int):")


@pytest.mark.parametrize(
    "content",
    [b"not json", b'{"no_cells": []}', b"[]", b'{"cells": [{"cell_type": "code"}]}'],
)
def test_read_source_code_rejects_a_broken_notebook(content: bytes):
    with pytest.raises(InvalidNotebookException):
        read_source_code(content)


def test_parse_source_code_rejects_invalid_python():
    with pytest.raises(InvalidNotebookException):
        asyncio.run(parse_source_code("def broken(:", ParserFunction.DSPIPELINES))


def test_parse_source_code_reports_an_unreachable_parser(monkeypatch):
    def refuse(*args, **kwargs):
        raise httpx.ConnectError("refused")

    monkeypatch.setattr(httpx, "post", refuse)

    with pytest.raises(NotebookParserUnavailableException):
        asyncio.run(parse_source_code("x = 1", ParserFunction.VESPUCCI))
