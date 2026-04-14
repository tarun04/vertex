import networkx as nx

class GraphBuilder:
    def build(self, events: list[dict]) -> nx.DiGraph:
        G = nx.DiGraph()
        
        # First pass: Add all files and symbols as nodes
        for event in events:
            if event["type"] == "SymbolEvent":
                node_id = f"{event['file']}::{event['name']}"
                G.add_node(node_id, type="symbol", kind=event["kind"], file=event["file"], line=event["line"])
                # Add file node
                G.add_node(event["file"], type="file")
                # Connect symbol to file
                G.add_edge(node_id, event["file"], type="contains")
                
            elif event["type"] == "ImportEvent":
                G.add_node(event["source"], type="file")
                G.add_node(event["target"], type="module")
                G.add_edge(event["source"], event["target"], type="imports")
                
            elif event["type"] == "RationaleEvent":
                # Attach rationale to nearest symbol in the same file
                pass # Handled in a second pass

        # Second pass: Attach rationales
        for event in events:
            if event["type"] == "RationaleEvent":
                # Find symbols in the same file
                symbols = [n for n, d in G.nodes(data=True) if d.get("type") == "symbol" and d.get("file") == event["file"]]
                if symbols:
                    # Find closest symbol by line number
                    closest = min(symbols, key=lambda n: abs(G.nodes[n]["line"] - event["line"]))
                    
                    # Store rationale in node data
                    node_data = G.nodes[closest]
                    if "rationales" not in node_data:
                        node_data["rationales"] = []
                    node_data["rationales"].append({
                        "type": event["rationale_type"],
                        "text": event["text"],
                        "line": event["line"]
                    })
                    
        return G
