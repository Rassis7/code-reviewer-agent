from langgraph.graph import StateGraph, MessagesState, START
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from typing import Any
from .prompts import SYSTEM_PROMPT
from dotenv import load_dotenv

load_dotenv()


class ReviewerState(MessagesState):
    pass


class CodeReviewerGraph:

    def __init__(self, id: str, model: str, temperature: int, tools: list[Any]):
        # Essa thread do langgraph pode ser por usuário, conversa, etc
        self.thread = {"configurable": {"thread_id": id}}
        self.tools = tools
        # já passa as tools no start da llm
        self.llm = ChatOpenAI(model=model, temperature=temperature).bind_tools(
            self.tools
        )
        self.graph = self.build_graph()

    # --------------------------------------
    #              UTILS
    # --------------------------------------
    def save_graph_schemas(self, graph):
        from datetime import datetime

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        file_path = f"src/schemas/graph_schema_{timestamp}.mmd"

        mermaid_code = graph.get_graph(xray=True).draw_mermaid()
        with open(file_path, "w") as file:
            file.write(mermaid_code)

    # --------------------------------------
    #              Nodes
    # --------------------------------------
    def make_assistant_node(self, system_prompt):
        prompt = ChatPromptTemplate.from_messages(
            [
                ("system", system_prompt),
                MessagesPlaceholder(variable_name="messages"),
            ]
        )

        chain = prompt | self.llm

        def assistant_node(state: ReviewerState) -> ReviewerState:
            llm_response = chain.invoke({"messages": state["messages"]})
            return {"messages": [llm_response]}

        return assistant_node

    # --------------------------------------
    #              Compiler
    # --------------------------------------
    def build_graph(self):
        analyst_node = self.make_assistant_node(system_prompt=SYSTEM_PROMPT)
        # inicializar
        builder = StateGraph(ReviewerState)
        # Nodes
        builder.add_node("analyst", analyst_node)
        builder.add_node("tools", ToolNode(self.tools))  # -> node de tools
        # Edges
        builder.add_edge(START, "analyst")  # -> Cria as edges
        builder.add_conditional_edges("analyst", tools_condition)
        # Como funciona o código acima👆
        # START -> vai para o "analysts" -> aqui ele vai decidir se vai para "tools" -> vai disparar as respostas que voltará para "analysts"
        # Isso é o ReAct: faz o reasoning
        #                                 -> LOOP:
        #                                   - vai para actions
        #                                   - observa o resultado das actions
        #                                   - se tiver que fazer mais action, segue o loop
        #                                 -> Quando achar que está satisfeito, ele vai para a condição de parada
        builder.add_edge("tools", "analyst")  # -> Cria as edges

        # Memory
        memory = InMemorySaver()
        graph = builder.compile(checkpointer=memory)

        self.save_graph_schemas(graph)

        return graph

    def review(self, input_msg: str):
        message_state = {"messages": [HumanMessage(content=input_msg)]}

        last_state: dict[str, Any] | Any | None = None
        for state in self.graph.stream(
            message_state, config=self.thread, stream_mode="values"
        ):

            last_state = state

        if last_state is None:
            raise ValueError("Graph did not return any state.")

        state_vals = (
            last_state.get("channel_value") or last_state.get("values") or last_state
        )
        messages = state_vals.get("messages", [])
        answer = messages[-1].content

        return answer
