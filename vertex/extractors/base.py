from pathlib import Path
import re

class ExtractionEngine:
    def __init__(self):
        # In a real implementation, we would initialize tree-sitter here
        pass

    def extract(self, file_path: Path, root_path: Path) -> list[dict]:
        """
        Extracts VertexEvents from a file.
        Returns a list of dictionaries representing the events.
        """
        rel_path = str(file_path.relative_to(root_path))
        events = []
        
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
                lines = content.split("\n")
        except Exception as e:
            print(f"Error reading {file_path}: {e}")
            return events

        # 1. Rationale Extraction (Regex-based pass)
        rationale_patterns = [
            (r"#\s*(WHY|HACK|NOTE):\s*(.*)", "python"),
            (r"//\s*(WHY|HACK|NOTE):\s*(.*)", "js")
        ]
        
        for i, line in enumerate(lines):
            for pattern, lang in rationale_patterns:
                match = re.search(pattern, line, re.IGNORECASE)
                if match:
                    events.append({
                        "type": "RationaleEvent",
                        "file": rel_path,
                        "line": i + 1,
                        "rationale_type": match.group(1).upper(),
                        "text": match.group(2).strip()
                    })

        # 2. Symbol & Import Extraction (Mocked for now, would use tree-sitter)
        # We will do a very basic regex extraction for demonstration
        if file_path.suffix == ".py":
            for i, line in enumerate(lines):
                # Class
                match = re.match(r"^\s*class\s+([A-Za-z0-9_]+)", line)
                if match:
                    events.append({
                        "type": "SymbolEvent",
                        "file": rel_path,
                        "name": match.group(1),
                        "kind": "class",
                        "line": i + 1,
                        "dependencies": []
                    })
                # Function
                match = re.match(r"^\s*def\s+([A-Za-z0-9_]+)", line)
                if match:
                    events.append({
                        "type": "SymbolEvent",
                        "file": rel_path,
                        "name": match.group(1),
                        "kind": "function",
                        "line": i + 1,
                        "dependencies": []
                    })
                # Import
                match = re.match(r"^\s*(?:from|import)\s+([A-Za-z0-9_\.]+)", line)
                if match:
                    events.append({
                        "type": "ImportEvent",
                        "file": rel_path,
                        "source": rel_path,
                        "target": match.group(1),
                        "line": i + 1
                    })
                    
        elif file_path.suffix in [".js", ".ts", ".jsx", ".tsx"]:
            for i, line in enumerate(lines):
                # Function/Class
                match = re.search(r"(?:class|function)\s+([A-Za-z0-9_]+)", line)
                if match:
                    events.append({
                        "type": "SymbolEvent",
                        "file": rel_path,
                        "name": match.group(1),
                        "kind": "function_or_class",
                        "line": i + 1,
                        "dependencies": []
                    })
                # Import
                match = re.search(r"import\s+.*from\s+['\"]([^'\"]+)['\"]", line)
                if match:
                    events.append({
                        "type": "ImportEvent",
                        "file": rel_path,
                        "source": rel_path,
                        "target": match.group(1),
                        "line": i + 1
                    })

        return events
