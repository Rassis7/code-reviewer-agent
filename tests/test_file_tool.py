from src.tools.file_tools import open_file_tool, save_file_tool


def test_open_file_tools_success(tmp_path):
    file_path = tmp_path / "test.txt"
    file_content = "Hello world"
    file_path.write_text(file_content, encoding="utf-8")

    result = open_file_tool(str(file_path))

    assert result == file_content


def test_open_file_tool_not_fount(tmp_path):
    fake_path = tmp_path / "test.txt"
    result = open_file_tool(str(fake_path))

    assert "Error: Arquivo não encontrado em" in result


def test_open_file_tool_error(monkeypatch):
    def mock_open(*args, **kwargs):
        raise Exception("Unexpected Error")

    monkeypatch.setattr("builtins.open", mock_open)

    result = open_file_tool(None)

    assert "Error ao ler o arquivo" in result
    assert "Unexpected Error" in result


def test_save_file_tool_create_md(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    content = "# Relatório de Teste"
    result = save_file_tool(content)

    reports_dir = tmp_path / "reports"
    files = list(reports_dir.glob("report_*.md"))
    assert len(files) == 1

    created_file = files[0]
    assert created_file.exists()
    assert created_file.read_text(encoding="utf-8") == content

    assert "✅ Arquivo salvo com sucesso em:" in result


def test_save_file_tool_error(tmp_path, monkeypatch):
    def mock_open(*args, **kwargs):
        raise Exception("Unexpected Error")

    monkeypatch.setattr("builtins.open", mock_open)

    result = save_file_tool("conteudo de test")

    assert "❌ Erro ao salvar o arquivo:" in result
    assert "Unexpected Error" in result
