import networkx as nx

class GraphAnalyzer:
    def __init__(self, G: nx.DiGraph):
        self.G = G

    def analyze(self) -> dict:
        metrics = {}
        
        if len(self.G) == 0:
            return metrics

        # 1. Nexus Nodes (PageRank)
        try:
            pagerank = nx.pagerank(self.G)
            metrics["nexus_nodes"] = sorted(pagerank.items(), key=lambda x: x[1], reverse=True)[:5]
        except Exception:
            metrics["nexus_nodes"] = []

        # 2. Impact Radius (Out-degree as a proxy for k-hop reachability)
        out_degrees = dict(self.G.out_degree())
        metrics["impact_radius"] = sorted(out_degrees.items(), key=lambda x: x[1], reverse=True)[:5]

        # 3. Entry Points (In-degree == 0)
        in_degrees = dict(self.G.in_degree())
        metrics["entry_points"] = [n for n, d in in_degrees.items() if d == 0 and self.G.nodes[n].get("type") == "file"]

        # 4. Rationale Density
        total_symbols = sum(1 for n, d in self.G.nodes(data=True) if d.get("type") == "symbol")
        total_rationales = sum(len(d.get("rationales", [])) for n, d in self.G.nodes(data=True) if d.get("type") == "symbol")
        
        metrics["rationale_density"] = total_rationales / total_symbols if total_symbols > 0 else 0

        # 5. Coupling Anomaly (Simplified: edges between different modules)
        # In a real implementation, this would use shortest path calculations
        metrics["coupling_anomalies"] = []

        return metrics
