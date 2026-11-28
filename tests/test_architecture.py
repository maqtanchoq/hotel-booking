import ast
from pathlib import Path
import unittest


class ArchitectureTest(unittest.TestCase):
    def test_module_dependencies(self):
        modules = Path(__file__).resolve().parents[1] / "booking"
        allowed = {"rooms": set(), "payments": set(), "notifications": set(),
                   "reservations": {"booking.rooms", "booking.notifications"}}
        for name, allowed_dependencies in allowed.items():
            with self.subTest(module=name):
                tree = ast.parse((modules / f"{name}.py").read_text(encoding="utf-8"))
                dependencies = set()
                for entry in ast.walk(tree):
                    if isinstance(entry, ast.ImportFrom):
                        if entry.level:
                            self.fail(f"{name} uses an unchecked relative import")
                        dependencies.add(entry.module or "")
                    elif isinstance(entry, ast.Import):
                        dependencies.update(alias.name for alias in entry.names)
                crossing = {dep for dep in dependencies if dep == "booking" or dep.startswith("booking.")}
                self.assertLessEqual(crossing, allowed_dependencies)
