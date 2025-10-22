from pathlib import Path
from rich.console import Console
from rich.tree import Tree
from rich.live import Live
import itertools
import threading
import time
import traceback


blacklist = ["__pycache__", "node_modules", ".mypy_cache", ".venv", ".git"]


class TUI:

    def __init__(self, base_path: Path, graph):
        self.console = Console()
        self.base_path = base_path
        self.files_index: list[Path] = []  # Lista de arquivos indexados
        self.graph = graph
        self.spinner = itertools.cycle(("|", "/", "-", "\\"))

    def run(self):
        self.console.rule("[bold green]Bem-vindo aod Revisor de Código")
        self.console.print(f"Caminho selecionado: [cyan]{self.base_path}[/]\n")

        tree = self._build_tree(self.base_path)
        self.console.print(tree)

        self._ask()

    def _build_tree(self, path: Path) -> Tree:
        """Constrói árvore de arquivos do diretório"""
        tree = Tree(f"[bold blue]{path}[/]")
        self._walk(path, tree)
        return tree

    def _walk(self, path: Path, tree: Tree):
        """Itera no diretório principal e filhos e adiciona-os ao nó da árvore"""
        entries = sorted(
            list(path.iterdir()), key=lambda p: (p.is_file(), p.name.lower())
        )
        for item in entries:
            # Black list
            if item.name in blacklist:
                continue
            # Recursão para pastas
            if item.is_dir():
                branch = tree.add(f"[bold magenta]{item.name}/[/]")
                self._walk(item, branch)
            else:
                index = len(self.files_index) + 1
                branch = tree.add(f"[yellow]{index}[/] - {item.name}")
                self.files_index.append(item)

    def _ask(self):
        if not self.files_index:
            self.console.print("[red]Nenhum arquivo encontrado.[/]")
            return
        choice = self.console.input(
            "\nSelecione um arquivo pelo número do index (ou ENTER para sair):"
        )
        if not choice.strip():
            return

        try:
            # Pega o valor selecionado e tira um (índices começam com zero)
            idx = int(choice) - 1
            if 0 <= idx < len(self.files_index):
                file_path = self.files_index[idx]
                self.console.print(f"\n[green]Você selecionou:[/] [cyan]{file_path}[/]")
                response = None

                def generate_response():
                    nonlocal response
                    try:
                        response = self.graph.review(str(file_path).replace("\\", "/"))
                    except Exception as e:
                        print(traceback.format_exc())
                        response = f"Erro: {e}"

                # Cria uma thread para esperar o generate_response acabar (async)
                thread = threading.Thread(target=generate_response)
                thread.start()

                # enquanto aguarda a thread, mostra o spinner
                with Live("", console=self.console, refresh_per_second=10) as live:
                    while thread.is_alive():
                        live.update(
                            f"[bold cyan]🤖 IA está processando...{next(self.spinner)}[/]"
                        )
                        time.sleep(0.1)

                self.console.print(f"[bold blue]{response}")
                self.console.print(f"[green]✅ Processamento concluído[/]")

            else:
                self.console.print("[red] Número inválido[/]")

        except ValueError:
            print(traceback.format_exc())
            self.console.print("[red]Entrada inválida[/]")
