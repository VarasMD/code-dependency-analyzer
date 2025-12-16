import networkx as nx
from typing import List, Dict, Any, Tuple

class GraphBuilder:
    def __init__(self):
        self.graph = nx.DiGraph()

    def add_node(self, file_id: str, **attrs):
        self.graph.add_node(file_id, **attrs)

    def add_edge(self, source: str, target: str, type: str = 'import'):
        self.graph.add_edge(source, target, type=type)

    def calculate_metrics(self) -> Dict[str, Any]:
        """
        Calculates global graph metrics.
        """
        try:
            cycles = list(nx.simple_cycles(self.graph))
            # Filter cycles to keep only non-trivial ones if needed, 
            # though simple_cycles returns elementary cycles.
        except ImportError:
            # Fallback if extremely large graph or recursion issues (rare for MVP)
            cycles = []

        # Top critical nodes by PageRank
        try:
            pagerank = nx.pagerank(self.graph)
            top_critical = sorted(pagerank.items(), key=lambda x: x[1], reverse=True)[:5]
        except:
            top_critical = []

        return {
            "total_files": self.graph.number_of_nodes(),
            "total_dependencies": self.graph.number_of_edges(),
            "cycles_count": len(cycles),
            "cycles": cycles,
            "top_critical_files": [node for node, score in top_critical],
            "average_degree": sum(dict(self.graph.degree()).values()) / max(1, self.graph.number_of_nodes())
        }

    def get_file_metrics(self, file_id: str) -> Dict[str, Any]:
        if file_id not in self.graph:
            return {}
            
        in_degree = self.graph.in_degree(file_id)
        out_degree = self.graph.out_degree(file_id)
        
        return {
            "fan_in": in_degree,
            "fan_out": out_degree,
            # Simple heuristic: unstable if high Fan-out, stable if high Fan-in
            "instability": out_degree / (in_degree + out_degree) if (in_degree + out_degree) > 0 else 0
        }
