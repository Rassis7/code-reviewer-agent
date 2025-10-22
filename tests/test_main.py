import pytest
from unittest.mock import patch, MagicMock
import sys
import src.main as main_file


@pytest.fixture
def mock_tui():
    with patch("src.main.TUI", autospec=True) as mock_class:
        instance = mock_class.return_value
        instance.run = MagicMock()
        yield mock_class


@pytest.fixture
def mock_graph():
    with patch("src.main.CodeReviewerGraph", autospec=True) as mock_class:
        yield mock_class


def test_no_arguments(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["main.py"])

    with pytest.raises(SystemExit) as e:
        main_file.main()
    assert e.value.code == 1

    output = capsys.readouterr().out
    assert "Uso: programa.py <caminho>" in output


def test_invalid_args(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["main.py", "wrong/path/dir"])

    with pytest.raises(SystemExit) as e:
        main_file.main()
    assert e.value.code == 1

    output = capsys.readouterr().out
    assert "não existe" in output


def test_valid_args(monkeypatch, tmp_path, mock_tui, mock_graph):
    path = tmp_path / "meu_projeto"
    path.mkdir()

    monkeypatch.setattr(sys, "argv", ["main.py", str(path)])

    main_file.main()

    mock_graph.assert_called_once
    args, kwargs = mock_graph.call_args
    assert kwargs["id"] == "some_id"
    assert kwargs["model"] == "gpt-4o-mini"

    mock_tui.assert_called_once_with(path, mock_graph.return_value)
    mock_tui.return_value.run.assert_called_once()
