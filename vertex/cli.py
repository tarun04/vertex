import argparse
import sys
from pathlib import Path
from vertex.core.pipeline import run_pipeline

def main():
    parser = argparse.ArgumentParser(description="Project Vertex: Deterministic Knowledge Graph for Code")
    parser.add_argument("path", type=str, nargs="?", default=".", help="Path to the repository to analyze")
    parser.add_argument("--clear-cache", action="store_true", help="Clear the extraction cache before running")
    parser.add_argument("--mcp", action="store_true", help="Run as an MCP server")
    
    args = parser.parse_args()
    
    if args.mcp:
        from vertex.export.mcp import run_mcp_server
        run_mcp_server(args.path)
        return

    target_path = Path(args.path).resolve()
    if not target_path.exists():
        print(f"Error: Path {target_path} does not exist.")
        sys.exit(1)
        
    print(f"Starting Vertex analysis on {target_path}...")
    run_pipeline(target_path, clear_cache=args.clear_cache)

if __name__ == "__main__":
    main()
