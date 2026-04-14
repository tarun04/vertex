import networkx as nx

class ClusterManager:
    def __init__(self, G: nx.DiGraph):
        self.G = G

    def cluster(self) -> dict:
        # In a real implementation, we would use leidenalg
        # For this prototype, we'll use networkx's built-in community detection (greedy modularity)
        # Convert to undirected for community detection
        undirected_G = self.G.to_undirected()
        
        communities = {}
        if len(undirected_G) > 0:
            try:
                from networkx.algorithms.community import greedy_modularity_communities
                c = greedy_modularity_communities(undirected_G)
                for i, comm in enumerate(c):
                    communities[f"community_{i}"] = list(comm)
                    # Assign community ID to nodes
                    for node in comm:
                        self.G.nodes[node]["community"] = i
            except Exception as e:
                print(f"Clustering failed: {e}")
                
        return communities
