import json
from typing import List, Dict, Any
from dataclasses import dataclass, field
from langgraph.graph import StateGraph, END
from orchestrator import tm_client
from orchestrator.mcp_manager import MCPAdapterClient
from langchain_core.tools import Tool
from langgraph.prebuilt.tool_node import ToolNode

mcp = MCPAdapterClient()

@dataclass
class FlowState:
    tenant_id: str
    tasks: List[Dict[str, Any]] = field(default_factory=list)
    artifacts: Dict[str, Any] = field(default_factory=dict)


def mark_in_progress(state: FlowState, ctx: Dict[str, Any]) -> FlowState:
    t = ctx["task"]
    print(f"[{t['id']}] ✅ Marking as IN_PROGRESS: {t['title']}")
    state.artifacts[f"task_{t['id']}_in_progress"] = True
    return state


def mark_done(state: FlowState, ctx: Dict[str, Any]) -> FlowState:
    t = ctx["task"]
    print(f"[{t['id']}] ✅ Marking as DONE: {t['title']}")
    state.artifacts[f"task_{t['id']}_done"] = True
    return state


def doc_write_node(state: FlowState, ctx: Dict[str, Any]) -> FlowState:
    t = ctx["task"]
    task = ctx["task"]
    print(f"[{task['id']}] 📝 Calling MCP Docs.UpsertPage for: {task['title']}")

    mcp.call(
        "Docs.UpsertPage",
        {
            "database_id": "design-docs",
            "properties": {
                "Name": {"title": [{"text": {"content": f"{task['title']} Doc"}}]}
            },
        },
    )

    state.artifacts[f"doc_written_{task['id']}"] = True
    return state


async def build_graph(tasks: List[Dict[str, Any]], steps: List[Dict[str, Any]]) -> StateGraph:
    graph = StateGraph(FlowState)

    # 加载 MCP 工具并构造工具映射
    tools = await mcp.load_tools()

    graph.add_node("root", lambda state: state)
    graph.set_entry_point("root")

    entry_nodes = {}
    done_nodes = {}

    for task in tasks:
        tid = task["id"]
        name_start = f"task_{tid}_in_progress"
        name_done = f"task_{tid}_done"

        graph.add_node(
            name_start, lambda s, ctx={"task": task}: mark_in_progress(s, ctx)
        )
        graph.add_node(name_done, lambda s, ctx={"task": task}: mark_done(s, ctx))

        entry_nodes[tid] = name_start
        done_nodes[tid] = name_done

        # call tools based on plan steps
        has_doc = False
        for step in steps:
            if step["bind_task"] == tid:
                tool_node_name = f"task_{tid}_{step['action'].lower()}"
                
                if "action" in step:
                    graph.add_node(tool_node_name, ToolNode(tools))
                    graph.add_edge(name_start, tool_node_name)
                    graph.add_edge(tool_node_name, name_done)
                    has_doc = True

        if not has_doc:
            graph.add_edge(name_start, name_done)

    # 添加依赖边
    for task in tasks:
        tid = task["id"]
        for dep in task.get("dependencies", []):
            if dep in entry_nodes and tid in done_nodes:
                graph.add_edge(done_nodes[dep], entry_nodes[tid])

    # 添加 root → 首节点
    for task in tasks:
        if not task.get("dependencies"):
            graph.add_edge("root", entry_nodes[task["id"]])

    # 所有任务最终指向 END
    for tid in done_nodes:
        graph.add_edge(done_nodes[tid], END)

    return graph


def visualize(graph: StateGraph, filename="graph.png"):
    try:
        graph.get_graph().draw_png(filename)
        print(f"✅ Graph visualized: {filename}")
    except Exception as e:
        print("⚠️ Visualization failed (make sure you installed pydot+graphviz):", e)


async def main():
    tm_output = tm_client.parse_prd()

    tasks = tm_output["tasks"]
    steps = tm_output["plan"]["steps"]

    state = FlowState(tenant_id="demo", tasks=tasks)

    graph_def = await build_graph(tasks, steps)
    graph = graph_def.compile()

    result = graph.invoke(state)

    print("\n🎯 Final artifacts:\n", json.dumps(result, indent=2))

    visualize(graph_def)


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
