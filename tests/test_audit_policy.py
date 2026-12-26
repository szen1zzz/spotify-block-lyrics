import datetime
import importlib.util
import tempfile
import unittest
from pathlib import Path

location = Path(__file__).resolve().parents[1] / "packaging/audit_policy.py"
spec = importlib.util.spec_from_file_location("audit_policy", location)
policy = importlib.util.module_from_spec(spec)
spec.loader.exec_module(policy)


class AuditPolicyTests(unittest.TestCase):
    def evaluate(
        self,
        *,
        version="13.0.0",
        advisory=policy.ADVISORY,
        today=None,
        source=None,
        fixes=None,
    ):
        report = {
            "dependencies": [
                {
                    "name": "pillow",
                    "version": version,
                    "vulns": [{"id": advisory, "fix_versions": fixes or []}],
                }
            ]
        }
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "sample.py").write_text(
                source or 'from PIL import Image\nImage.new("L", (1, 1))\n'
            )
            return policy.evaluate(report, root, today or datetime.date(2026, 12, 26))

    def test_exact_documented_exception(self):
        accepted, rejected = self.evaluate()
        self.assertEqual(len(accepted), 1)
        self.assertFalse(rejected)

    def test_expired_exception_is_rejected(self):
        self.assertTrue(self.evaluate(today=datetime.date(2027, 1, 27))[1])

    def test_other_advisories_and_versions_are_rejected(self):
        self.assertTrue(self.evaluate(advisory="UNRELATED-ADVISORY")[1])
        self.assertTrue(self.evaluate(version="13.0.1")[1])

    def test_available_patch_requires_reassessment(self):
        self.assertTrue(self.evaluate(fixes=["13.0.1"])[1])

    def test_affected_or_unreviewed_pillow_operations_are_rejected(self):
        self.assertTrue(self.evaluate(source="from PIL import ImageMath\n")[1])
        self.assertTrue(
            self.evaluate(source='from PIL import Image\nImage.open("sample")\n')[1]
        )


if __name__ == "__main__":
    unittest.main()
