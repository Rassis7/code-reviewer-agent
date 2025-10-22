from datetime import datetime
import os


def open_file_tool(filepath: str):
    """
    Essa ferramenta deve ser usada para abrir o arquivo de código vindo do caminho do diretório recebido em filepath
    - Argumentos:
      - filepath: str (com caminho do arquivo a ser aberto)
    - Retorno:
      - str (o conteúdo do arquivo ou uma mensagem de erro)
    """
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return f"Error: Arquivo não encontrado em {filepath}"
    except Exception as e:
        return f"Error ao ler o arquivo: {e}"


def save_file_tool(content: str):
    """
    Essa ferramenta deve ser usada para criar ou sobrescrever um arquivo .md com conteúdo fornecido.
    - Argumentos:
      - content: str (relatório a ser salvo)
    - Retorno:
      - str (mensagem de sucesso ou um mensagem de erro)
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = f"reports/report_{timestamp}.md"

    if not path.endswith(".md"):
        path += ".md"
    try:
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return f"✅ Arquivo salvo com sucesso em: {os.path.abspath(path)}"
    except Exception as e:
        return f"❌ Erro ao salvar o arquivo: {e}"
