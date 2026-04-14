from pathlib import Path

def generate_report(root_path: Path, graph_data: dict):
    metrics = graph_data.get("metrics", {})
    
    report = ["# Project Vertex: Executive Report\n"]
    
    report.append("## 🏛️ Architectural Pillars (Nexus Nodes)")
    report.append("These nodes are central to the repository's structure:\n")
    for node, score in metrics.get("nexus_nodes", []):
        report.append(f"- **`{node}`** (Score: {score:.4f})")
        
    report.append("\n## ⚠️ Fragility Warning (Impact Radius)")
    report.append("Changes to these nodes will have the widest impact:\n")
    for node, degree in metrics.get("impact_radius", []):
        report.append(f"- **`{node}`** (Out-degree: {degree})")
        
    report.append("\n## 🚪 Entry Points")
    report.append("Files with no incoming dependencies:\n")
    for node in metrics.get("entry_points", [])[:10]:
        report.append(f"- `{node}`")
        
    report.append(f"\n## 🧠 Technical Debt (Rationale Density)")
    report.append(f"Overall Rationale Density: **{metrics.get('rationale_density', 0):.2f}** rationales per symbol.\n")
    
    report_path = root_path / ".vertex" / "REPORT.md"
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(report))
