from typing import TypedDict, List, Optional, Dict, Any

class GraphState(TypedDict):
    question: str
    retrieved: List[str]          # plain texts of retrieved nodes
    mcp_results: Dict[str, Any]   # structured results if used
    answer: Optional[str]
    file_context: Optional[str]   # filename hint for MCP
