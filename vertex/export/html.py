import json
from pathlib import Path

def export_html(root_path: Path, graph_data: dict):
    html_content = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Project Vertex - Knowledge Graph</title>
    <style>
        body { margin: 0; padding: 0; font-family: 'Inter', sans-serif; background: #0f172a; color: #f8fafc; }
        #container { width: 100vw; height: 100vh; }
        #ui { position: absolute; top: 20px; left: 20px; background: rgba(15, 23, 42, 0.8); padding: 20px; border-radius: 8px; border: 1px solid #334155; backdrop-filter: blur(10px); max-width: 300px; }
        h1 { margin: 0 0 10px 0; font-size: 1.5rem; }
        p { margin: 0 0 15px 0; font-size: 0.9rem; color: #94a3b8; }
        .stat { display: flex; justify-content: space-between; margin-bottom: 8px; font-size: 0.85rem; }
        .stat-value { font-family: monospace; color: #38bdf8; }
    </style>
</head>
<body>
    <div id="ui">
        <h1>Project Vertex</h1>
        <p>Deterministic Knowledge Graph</p>
        <div id="stats"></div>
    </div>
    <div id="container"></div>
    
    <!-- We would include Sigma.js and Graphology here in a real implementation -->
    <script>
        const graphData = """ + json.dumps(graph_data) + """;
        
        document.getElementById('stats').innerHTML = `
            <div class="stat"><span>Nodes</span> <span class="stat-value">${graphData.nodes.length}</span></div>
            <div class="stat"><span>Edges</span> <span class="stat-value">${graphData.edges.length}</span></div>
            <div class="stat"><span>Communities</span> <span class="stat-value">${Object.keys(graphData.communities).length}</span></div>
            <div class="stat"><span>Rationale Density</span> <span class="stat-value">${(graphData.metrics.rationale_density || 0).toFixed(2)}</span></div>
        `;
        
        console.log("Graph Data loaded:", graphData);
        // Sigma.js initialization would go here
    </script>
</body>
</html>"""

    html_path = root_path / ".vertex" / "index.html"
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html_content)
