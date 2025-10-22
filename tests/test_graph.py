import pytest
from unittest.mock import MagicMock, patch
from src.module.graph import CodeReviewerGraph


@pytest.fixture
def mock_llm(monkeypatch):
    mock_instance = MagicMock()
    mock_instance.bind_tools.return_value = mock_instance
    mock_instance.invoke.return_value = MagicMock(content="LLM Response Mock")
    monkeypatch.setattr("module.graph.ChatOpenAI", lambda **kwargs: mock_instance)

    return mock_instance


def mock_open_file_tool(filepath: str) -> str:
    """
    Essa ferramenta deve ser usada para abrir o arquivo de código vindo do caminho do diretório recebido em filepath
    - Argumentos:
      - filepath: str (com caminho do arquivo a ser aberto)
    - Retorno:
      - str (o conteúdo do arquivo ou uma mensagem de erro)
    """
    return "print(test1)"


def mock_save_file_tool(content: str) -> str:
    """
    Essa ferramenta deve ser usada para criar ou sobrescrever um arquivo .md com conteúdo fornecido.
    - Argumentos:
      - content: str (relatório a ser salvo)
    - Retorno:
      - str (mensagem de sucesso ou um mensagem de erro)
    """
    return "✅ Arquivo salvo com sucesso em: mock/path/relatorio.md"


@pytest.fixture
def fake_tools():
    return [mock_open_file_tool, mock_save_file_tool]


def test_build_graph_nodes_edges(mock_llm, fake_tools):
    graph_instance = CodeReviewerGraph("some_id", "gpt-4o-mini", 0, fake_tools)

    compiled = graph_instance.graph

    assert hasattr(compiled, "stream")
    assert compiled.checkpointer is not None


def test_review_stream_and_return_response(mock_llm, fake_tools):
    graph_instance = CodeReviewerGraph("some_id", "gpt-4o-mini", 0, fake_tools)

    fake_message = MagicMock()
    fake_message.content = "Mocked Final Output"
    fake_state = {"values": {"messages": [fake_message]}}
    graph_instance.graph.stream = MagicMock(return_value=[fake_state])

    result = graph_instance.review("print('test')")
    assert "Mocked Final Output" in result
