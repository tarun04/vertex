import hashlib
import json
from pathlib import Path

class CacheManager:
    def __init__(self, root_path: Path):
        self.root_path = root_path
        self.cache_dir = root_path / ".vertex" / "cache"
        self.manifest_path = self.cache_dir / "manifest.json"
        self.manifest = {}
        self._init_cache()

    def _init_cache(self):
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        if self.manifest_path.exists():
            try:
                with open(self.manifest_path, "r", encoding="utf-8") as f:
                    self.manifest = json.load(f)
            except json.JSONDecodeError:
                self.manifest = {}

    def _compute_hash(self, file_path: Path) -> str:
        hasher = hashlib.sha256()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hasher.update(chunk)
        return hasher.hexdigest()

    def is_changed(self, file_path: Path) -> bool:
        rel_path = str(file_path.relative_to(self.root_path))
        current_hash = self._compute_hash(file_path)
        
        if rel_path not in self.manifest or self.manifest[rel_path] != current_hash:
            return True
        return False

    def update(self, file_path: Path):
        rel_path = str(file_path.relative_to(self.root_path))
        self.manifest[rel_path] = self._compute_hash(file_path)

    def save(self):
        with open(self.manifest_path, "w", encoding="utf-8") as f:
            json.dump(self.manifest, f, indent=2)

    def clear(self):
        self.manifest = {}
        if self.manifest_path.exists():
            self.manifest_path.unlink()
