"""股票投资智能体 - LangGraph 图定义。"""

from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph import END, StateGraph
from langgraph.graph.state import CompiledStateGraph

from agent.nodes import (
    analyze_node,
    call_model,
    router,
    stock_query_node,
    market_sentiment_analysis,
)
from agent.state import AgentState


def build_graph(
    checkpointer: BaseCheckpointSaver | None = None,
) -> CompiledStateGraph:
    """构建股票投资智能体图。

    Args:
        checkpointer: 持久化检查点。当通过 langgraph dev 部署时不传，
                      平台会自动处理；本地直接调用时可传入 MemorySaver()。

    Returns:
        编译好的 StateGraph 实例
    """
    workflow = StateGraph(AgentState)

    # 注册节点
    workflow.add_node("call_model", call_model)
    workflow.add_node("market_sentiment_analysis", market_sentiment_analysis)
    workflow.add_node("stock_query", stock_query_node)
    workflow.add_node("analyze", analyze_node)

    # 设置入口
    workflow.set_conditional_entry_point(
        router,
        {
            "call_model": "call_model",
            "stock_query": "stock_query",
            "analyze": "analyze",
            "market_sentiment_analysis": "market_sentiment_analysis",
            "respond": END,
        },
    )

    # 边：call_model -> 路由
    workflow.add_conditional_edges(
        "call_model",
        router,
        {
            "call_model": "call_model",
            "market_sentiment_analysis": "market_sentiment_analysis",
            "stock_query": "stock_query",
            "analyze": "analyze",
            "respond": END,
        },
    )

    # 边：market_sentiment_analysis -> 路由
    workflow.add_conditional_edges(
        "market_sentiment_analysis",
        router,
        {
            "call_model": "call_model",
            "market_sentiment_analysis": "market_sentiment_analysis",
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
            "market_sentiment_analysis": "market_sentiment_analysis",
            "stock_query": "stock_query",
            "analyze": "analyze",
            "respond": END,
        },
    )

    # 边：analyze -> 回复
    # workflow.add_edge("analyze", END)

    # 持久化（不传则由 langgraph 平台自动管理）
    if checkpointer:
        return workflow.compile(checkpointer=checkpointer)

    return workflow.compile()


graph = build_graph()
