import json
from typing import List
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_core.tools import Tool


class MCPAdapterClient:
    def __init__(self, mcp_config: str = "/Users/xiuxuming/Projects/python-langgraph-workflow/orchestrator/registry.json"):
        """Initialize the MCPAdapterClient with the given MCP configuration file.
        Args:
            mcp_config (str): Path to the MCP configuration file.
        """
        with open(mcp_config, "r") as f:
            config = json.load(f)
            
        if "mcpServers" not in config:
            raise ValueError("Invalid MCP config file: missing 'mcpServers' key")
        self.client = MultiServerMCPClient(config["mcpServers"])

    async def load_tools(self) -> List[Tool]:
        """
        Asynchronously load all tools from configured MCP servers.
        Returns a list of LangChain-compatible Tool objects.
        """
        tools = await self.client.get_tools()
        return tools

    def shutdown(self):
        """
        Cleanly close MCP client sessions.
        """
        self.client.__aexit__(None, None, None)