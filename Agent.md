# Code Review Bot – Agente

## Visão geral
O projeto implementa um agente para revisão automatizada de código. Ele utiliza LangGraph para orquestrar chamadas a um modelo OpenAI (`ChatOpenAI`) com ferramentas auxiliares que carregam e salvam arquivos. A entrada do usuário é feita por meio de uma interface de terminal (`rich`) que permite explorar o diretório alvo e solicitar uma análise localizada.

## Componentes principais
- `src/main.py`: ponto de entrada da aplicação. Recebe o caminho do projeto que será analisado, instancia o grafo e inicializa a TUI.
- `src/interface/tui.py`: interface textual responsável por listar arquivos, capturar a seleção do usuário e exibir o progresso/resposta do agente. Execute o grafo em uma _thread_ separada enquanto mostra um _spinner_.
- `src/module/graph.py`: constrói o `StateGraph` do LangGraph. O grafo possui um nó principal (`analyst`) que executa o LLM e um nó de ferramentas (`ToolNode`). A memória gerenciada por `InMemorySaver` mantém o estado da conversa por _thread_.
- `src/module/prompts.py`: contém o `SYSTEM_PROMPT` que guia o comportamento de revisão de código.
- `src/tools/file_tools.py`: conjunto de ferramentas disponíveis para o agente. `open_file_tool` lê arquivos selecionados e `save_file_tool` persiste o relatório Markdown gerado na pasta `reports/`.
- `tests/test_graph.py`: testes unitários que validam a construção do grafo e o fluxo de revisão.

## Fluxo do agente
1. Usuário executa `python -m src.main <caminho-do-projeto>`.
2. A TUI lista o conteúdo do diretório e guarda um índice em memória para cada arquivo.
3. Ao escolher um arquivo, a TUI encaminha o caminho completo para `CodeReviewerGraph.review`.
4. O grafo injeta a mensagem do usuário (`HumanMessage`) e delega ao nó `analyst` (LLM) que, se necessário, chama ferramentas via `tools_condition`.
5. Quando o LLM decide finalizar, a resposta final corresponde à mensagem retornada pelo nó `analyst`, e o relatório é salvo usando `save_file_tool`. A mensagem de sucesso do salvamento é apresentada na TUI.

## Ambiente e dependências
- Python ≥ 3.13.
- LangChain + LangGraph para composição do fluxo conversacional.
- `python-dotenv` para carregar variáveis de ambiente (`OPENAI_API_KEY`).
- `rich` para a interface de usuário no terminal.

## Arquivos gerados
Cada execução que salva um relatório cria um arquivo Markdown com carimbo de tempo dentro de `reports/`. Esses resultados não são versionados automaticamente; avalie se devem ser arquivados ou ignorados via `.gitignore`.

## Pontos de extensão
- Substituir o modelo (`model`/`temperature`) ao instanciar `CodeReviewerGraph`.
- Adicionar novas ferramentas à lista passada para o grafo, respeitando o contrato de retorno esperado pelo LangGraph.
- Ajustar o `SYSTEM_PROMPT` para alterar a cobertura do relatório ou o idioma de saída.
