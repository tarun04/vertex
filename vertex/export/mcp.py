import json
import sys
from pathlib import Path

def run_mcp_server(root_path: str):
    """
    A simple stdio-based MCP server implementation.
    """
    root = Path(root_path).resolve()
    graph_file = root / ".vertex" / "graph.json"
    
    if not graph_file.exists():
        print(json.dumps({"error": "Graph not found. Run vertex first."}))
        sys.exit(1)
        
    with open(graph_file, "r") as f:
        graph_data = json.load(f)
        
    nodes = {n[0]: n[1] for n in graph_data["nodes"]}
    
    print(json.dumps({"status": "ready", "message": "Vertex MCP Server running."}))
    
    # Simple REPL for MCP
    for line in sys.stdin:
        try:
            req = json.loads(line.strip())
            cmd = req.get("command")
            
            if cmd == "get_node_context":
                node_id = req.get("node")
                if node_id in nodes:
                    print(json.dumps({"result": nodes[node_id]}))
                else:
                    print(json.dumps({"error": f"Node {node_id} not found."}))
                    
            elif cmd == "list_anomalies":
                metrics = graph_data.get("metrics", {})
                print(json.dumps({"result": metrics.get("coupling_anomalies", [])}))
                
            else:
                print(json.dumps({"error": f"Unknown command: {cmd}"}))
                
        except json.JSONDecodeError:
            print(json.dumps({"error": "Invalid JSON"}))
        except Exception as e:
            print(json.dumps({"error": str(e)}))
