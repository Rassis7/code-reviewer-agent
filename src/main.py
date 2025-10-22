import sys
from pathlib import Path
from interface.tui import TUI
from module.graph import CodeReviewerGraph
from tools.file_tools import open_file_tool, save_file_tool


def main():
    # Verificar se todos argumentos estão presentes
    if len(sys.argv) < 2:
        print("Uso: programa.py <caminho>")
        sys.exit(1)
    # Verificar se o diretório é válido
    path = Path(sys.argv[1])
    if not path.exists():
        print(f"Error: o caminho '{path}' não existe.")
        sys.exit(1)
    # Inicializar o Grafo
    tool_kit = [open_file_tool, save_file_tool]
    graph = CodeReviewerGraph(
        id="some_id", model="gpt-4o-mini", temperature=0.5, tools=tool_kit
    )
    tui = TUI(path, graph)
    # Rodar ui
    tui.run()


if __name__ == "__main__":
    main()
