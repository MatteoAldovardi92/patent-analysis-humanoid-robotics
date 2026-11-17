"""Smoke tests for the clean greenfield repository layout."""

from pathlib import Path
import unittest

import src


class TestGreenfieldRepo(unittest.TestCase):
    """Verify package importability and clean greenfield baseline."""

    def test_src_package_version(self) -> None:
        self.assertTrue(hasattr(src, "__version__"))

    def test_legacy_quarantined_artifacts_removed(self) -> None:
        root = Path(__file__).resolve().parent.parent
        legacy_paths = [
            root / "docs" / "MASTERPLAN.md",
            root / "config" / "cpc_taxonomy.yaml",
            root / "config" / "sector.yaml",
            root / "src" / "sql",
            root / "outputs" / "cleaned_families.csv",
            root / "outputs" / "sample_data.csv",
        ]
        for path in legacy_paths:
            self.assertFalse(path.exists(), f"Legacy artifact should remain absent: {path}")


if __name__ == "__main__":
    unittest.main()
