import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
import zipfile

from adapters import build


class HostTests(unittest.TestCase):
    def test_portable_archives(self):
        for host in build.OFFICE:
            with self.subTest(host=host), zipfile.ZipFile(build.ROOT / "packages" / f"scout-{host}.zip") as z:
                files = build.bundle(host)
                self.assertEqual(files, {name: z.read(name) for name in z.namelist()})
                self.assertEqual(sum(name.endswith("SKILL.md") for name in files), 1)
                with tempfile.TemporaryDirectory() as tmp:
                    z.extractall(tmp)
                    for key,data in files.items():
                        self.assertTrue(key.endswith(".md") or key=="plugin.json")
                        for link in re.findall(r'\]\(([^)]+)\)',data.decode()):
                            if not link.startswith("https:"):
                                self.assertTrue((Path(tmp)/key).parent.joinpath(link).is_file(), link)

    def test_project_install(self):
        for host,folder in build.PROJECTS.items():
            with tempfile.TemporaryDirectory() as project:
                command = [sys.executable, str(build.ROOT/"adapters/build.py"),host,"--project",project]
                subprocess.run(command, check=True, capture_output=True)
                skill = Path(project)/folder/"skills/scout-research"
                self.assertTrue((skill/"SKILL.md").is_file())
                self.assertTrue((skill/"scripts/scout.py").is_file())
                self.assertNotEqual(subprocess.run(command,capture_output=True).returncode,0)

    def test_plugins(self):
        for host in ("codex","claude","antigravity"):
            files = build.bundle(host)
            key = "plugin.json" if host=="antigravity" else f".{host}-plugin/plugin.json"
            manifest = json.loads(files[key])
            self.assertEqual(manifest["name"],"scout")
            self.assertIn("skills/scout-research/scripts/server.py",files)
            self.assertEqual(sum(k.endswith("SKILL.md") for k in files),1)
        self.assertTrue(Path(build.config("opencode")["mcp"]["scout"]["command"][-1]).is_file())
        self.assertTrue(Path(build.config("deepseek")["mcpServers"]["scout"]["args"][-1]).is_file())
