from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re
import shutil
import subprocess


URL_RE = re.compile(r"(https?://[^\s]+)")


@dataclass
class CarmenLiukangImageSearch:
    repo_path: Path

    def _ensure_repo(self) -> Path:
        if not self.repo_path.exists():
            raise FileNotFoundError(
                f"image_search_products repo not found at {self.repo_path}"
            )
        run_file = self.repo_path / "run.py"
        if not run_file.exists():
            raise FileNotFoundError(f"run.py not found in {self.repo_path}")
        return run_file

    def _extract_1688_url(self, output: str) -> str:
        candidates = []
        for line in output.splitlines():
            for match in URL_RE.findall(line):
                if "1688.com" in match:
                    candidates.append(match)
        if not candidates:
            raise RuntimeError("No 1688 URL found in image search output")
        # Prefer image search results URLs
        for url in candidates:
            if "imgsearch" in url or "image" in url or "s.1688.com" in url:
                return url
        return candidates[0]

    def search(self, image_path: Path, timeout: int) -> str:
        run_file = self._ensure_repo()
        data_dir = self.repo_path / "data"
        data_dir.mkdir(parents=True, exist_ok=True)

        target_path = data_dir / "down.jpeg"
        shutil.copyfile(image_path, target_path)

        result = subprocess.run(
            ["python", str(run_file.name)],
            cwd=str(self.repo_path),
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        combined = "\n".join([result.stdout, result.stderr]).strip()
        if result.returncode != 0:
            raise RuntimeError(f"image_search_products failed: {combined}")

        return self._extract_1688_url(combined)
