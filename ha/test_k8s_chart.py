import shutil
import subprocess
import unittest
from pathlib import Path


K8S = Path(__file__).parent / "k8s"
HELM = shutil.which("helm") or K8S / "tools/helm"


@unittest.skipUnless(Path(HELM).is_file(), "local Helm not installed")
class K8SChartTest(unittest.TestCase):
    def render(self, *args):
        return subprocess.run([str(HELM), "template", "test", str(K8S / "chart"), *args],
                              text=True, capture_output=True, check=False)

    def test_default_networks_render(self):
        result = self.render()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.count("kind: NetworkAttachmentDefinition"), 19)
        self.assertEqual(result.stdout.count('"type": "host-local"'), 19)

    def test_duplicate_fixed_address_rejected(self):
        result = self.render("--set", "networks.amf=10.204.0.2")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("duplicate fixed NF IP", result.stderr)
