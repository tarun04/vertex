from pathlib import Path
from vertex.core.detect import Detector
from vertex.core.cache import CacheManager
from vertex.extractors.base import ExtractionEngine
from vertex.graph.builder import GraphBuilder
from vertex.graph.analysis import GraphAnalyzer
from vertex.graph.cluster import ClusterManager
from vertex.export.html import export_html
from vertex.export.report import generate_report
import json

def run_pipeline(root_path: Path, clear_cache: bool = False):
    print("Phase 1: Detection & Caching")
    detector = Detector(root_path)
    files = detector.walk()
    print(f"Found {len(files)} files to process.")

    cache = CacheManager(root_path)
    if clear_cache:
        cache.clear()

    print("Phase 2: Extraction Engine")
    engine = ExtractionEngine()
    all_events = []
    
    # Load previous events if they exist
    events_file = root_path / ".vertex" / "events.json"
    if events_file.exists() and not clear_cache:
        try:
            with open(events_file, "r") as f:
                all_events = json.load(f)
        except json.JSONDecodeError:
            pass

    # Filter out events for files that have changed
    changed_files = [f for f in files if cache.is_changed(f)]
    print(f"{len(changed_files)} files changed since last run.")
    
    changed_rel_paths = {str(f.relative_to(root_path)) for f in changed_files}
    all_events = [e for e in all_events if e.get("file") not in changed_rel_paths]

    for file_path in changed_files:
        events = engine.extract(file_path, root_path)
        all_events.extend(events)
        cache.update(file_path)

    cache.save()
    
    # Save all events
    with open(events_file, "w") as f:
        json.dump(all_events, f, indent=2)

    print("Phase 3: Graph Intelligence")
    builder = GraphBuilder()
    G = builder.build(all_events)
    
    analyzer = GraphAnalyzer(G)
    metrics = analyzer.analyze()
    
    clusterer = ClusterManager(G)
    communities = clusterer.cluster()
    
    # Save graph data
    graph_data = {
        "nodes": list(G.nodes(data=True)),
        "edges": list(G.edges(data=True)),
        "metrics": metrics,
        "communities": communities
    }
    
    graph_file = root_path / ".vertex" / "graph.json"
    with open(graph_file, "w") as f:
        json.dump(graph_data, f, indent=2)

    print("Phase 4: Export & Visualization")
    export_html(root_path, graph_data)
    generate_report(root_path, graph_data)
    
    print("Vertex analysis complete! Check .vertex/report.md and .vertex/index.html")
