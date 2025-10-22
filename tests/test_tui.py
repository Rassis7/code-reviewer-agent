import pytest
from pathlib import Path
from unittest.mock import MagicMock, patch
from src.interface.tui import TUI
from rich.tree import Tree


@pytest.fixture
def mock_graph():
    g = MagicMock()
    g.review.return_value = "#Relatório Mockado"

    return g


def test_build_tree_indexes(tmp_path, mock_graph):
    (tmp_path / "arquivo.py").write_text("print('test)")
    (tmp_path / "arquivo2.py").write_text("print('test2)")

    sub = tmp_path / "subdir"
    sub.mkdir()
    (sub / "arquivo3.py").write_text("print('test3)")

    tui = TUI(tmp_path, mock_graph)
    tree = tui._build_tree(tmp_path)

    assert isinstance(tree, Tree)

    assert len(tui.files_index) == 3
    for path in tui.files_index:
        assert path.exists()


def test_ask_no_files(capsys, mock_graph):
    tui = TUI(Path("."), mock_graph)
    tui.files_index = []
    tui.console = MagicMock()
    tui._ask()
    tui.console.print.assert_any_call("[red]Nenhum arquivo encontrado.[/]")


@patch("src.interface.tui.Live")
def test_ask_with_files(mock_live, mock_graph):
    fake_file = Path("arquivo_fake.py")
    tui = TUI(Path("."), mock_graph)
    tui.files_index = [fake_file]
    tui.console = MagicMock()
    tui.console.input.return_value = "1"

    tui._ask()

    mock_graph.review.assert_called_once_with(str(fake_file).replace("\\", "/"))
    tui.console.print.assert_any_call("[green]✅ Processamento concluído[/]")
