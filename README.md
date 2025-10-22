# Code Reviewer Bot

Ferramenta em linha de comando que usa LangGraph + OpenAI para revisar arquivos de código selecionados pelo usuário. A aplicação apresenta uma interface textual (TUI) baseada em `rich`, permitindo navegar pelo diretório alvo, escolher arquivos e gerar relatórios estruturados de revisão salvos automaticamente em Markdown.

## Recursos

- Navegação interativa do diretório por meio de uma TUI responsiva.
- Grafo conversacional (`langgraph`) que coordena o LLM e as ferramentas auxiliares.
- Ferramentas internas para leitura de arquivos (`open_file_tool`) e persistência de relatórios (`save_file_tool`).
- Relatórios detalhados contendo problemas, melhorias sugeridas, boas práticas e exemplos de correções.

## Pré-requisitos

- Python 3.13 ou superior.
- Variável de ambiente `OPENAI_API_KEY` com chave válida da API OpenAI.
- Recomenda-se `uv` para gerenciamento de dependências (há um `uv.lock` na raiz), mas você pode usar `pip` se preferir.

## Instalação

```bash
# Clonar o repositório
git clone <repo-url>
cd code-review-bot

# Criar ambiente virtual e instalar dependências (via uv)
uv sync
# ou, utilizando pip
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -e .
```

## Configuração

```bash
export OPENAI_API_KEY="sua-chave"
# opcionalmente, salve em um arquivo .env; python-dotenv fará a leitura automática
```

## Uso

```bash
python -m src.main /caminho/para/o/projeto-a-ser-revisado
```

1. A TUI exibirá a árvore de arquivos do caminho informado.
2. Escolha o índice do arquivo desejado para iniciar a revisão.
3. Aguarde o processamento da IA; o relatório será salvo em `reports/report_<timestamp>.md` e o caminho completo será exibido ao final.

## Testes

```bash
pytest
```

Documentação adicional

- Consulte `Agent.md` para uma visão detalhada da arquitetura do agente, fluxo de mensagens e pontos de extensão.

## Grafo

```mermaid
---
config:
  flowchart:
    curve: linear
---
graph TD;
	__start__([<p>__start__</p>]):::first
	analyst(analyst)
	tools(tools)
	__end__([<p>__end__</p>]):::last
	__start__ --> analyst;
	analyst -.-> __end__;
	analyst -.-> tools;
	tools --> analyst;
	classDef default fill:#f2f0ff,line-height:1.2
	classDef first fill-opacity:0
	classDef last fill:#bfb6fc
```
