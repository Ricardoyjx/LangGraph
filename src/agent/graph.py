"""股票投资智能体 - LangGraph 图定义。"""

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, StateGraph
from langgraph.graph.state import CompiledStateGraph

from agent.nodes import analyze_node, call_model, router, stock_query_node
from agent.state import AgentState


def build_graph() -> CompiledStateGraph:
    """构建股票投资智能体图。

    Returns:
        编译好的 StateGraph 实例
    """
    workflow = StateGraph(AgentState)

    # 注册节点
    workflow.add_node("call_model", call_model)
    workflow.add_node("stock_query", stock_query_node)
    workflow.add_node("analyze", analyze_node)

    # 设置入口
    workflow.set_conditional_entry_point(
        router,
        {
            "call_model": "call_model",
            "stock_query": "stock_query",
            "analyze": "analyze",
            "respond": END,
        },
    )

    # 边：call_model -> 路由
    workflow.add_conditional_edges(
        "call_model",
        router,
        {
            "call_model": "call_model",
            "stock_query": "stock_query",
            "analyze": "analyze",
            "respond": END,
        },
    )

    # 边：stock_query -> 路由
    workflow.add_conditional_edges(
        "stock_query",
        router,
        {
            "call_model": "call_model",
            "stock_query": "stock_query",
            "analyze": "analyze",
            "respond": END,
        },
    )

    # 边：analyze -> 回复
    workflow.add_edge("analyze", END)

    # 持久化
    checkpointer = MemorySaver()

    return workflow.compile(checkpointer=checkpointer)


graph = build_graph()
