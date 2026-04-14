import os
from pathlib import Path
import fnmatch

class Detector:
    def __init__(self, root_path: Path):
        self.root_path = root_path
        self.ignore_patterns = self._load_ignore_patterns()
        # Default ignores
        self.ignore_patterns.extend([".git", "node_modules", "__pycache__", "venv", ".venv", "dist", "build"])

    def _load_ignore_patterns(self) -> list[str]:
        ignore_file = self.root_path / ".vertexignore"
        patterns = []
        if ignore_file.exists():
            with open(ignore_file, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#"):
                        patterns.append(line)
        
        # Also load .gitignore if it exists
        gitignore = self.root_path / ".gitignore"
        if gitignore.exists():
            with open(gitignore, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#"):
                        patterns.append(line)
        return patterns

    def _should_ignore(self, path: Path) -> bool:
        rel_path = str(path.relative_to(self.root_path))
        for pattern in self.ignore_patterns:
            if fnmatch.fnmatch(rel_path, pattern) or fnmatch.fnmatch(path.name, pattern):
                return True
            if path.is_dir() and fnmatch.fnmatch(rel_path + "/", pattern):
                return True
        return False

    def walk(self) -> list[Path]:
        files_to_process = []
        for root, dirs, files in os.walk(self.root_path):
            root_path = Path(root)
            
            # Filter directories in-place to prevent os.walk from descending
            dirs[:] = [d for d in dirs if not self._should_ignore(root_path / d)]
            
            for file in files:
                file_path = root_path / file
                if not self._should_ignore(file_path):
                    # Filter by supported extensions
                    if file_path.suffix in [".py", ".js", ".ts", ".jsx", ".tsx"]:
                        files_to_process.append(file_path)
                        
        return files_to_process
