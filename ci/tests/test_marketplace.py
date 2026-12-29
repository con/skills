"""The repository root is one Claude Code plugin with every skill, and the marketplace lists only it."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from validate_skills import MARKETPLACE, PLUGIN, check_marketplace

ENTRY = {'name': 'con-mk', 'source': './'}
MANIFEST = {'name': 'con-mk', 'license': 'MIT'}


class MarketplaceTests(unittest.TestCase):
    def check(self, catalog, manifest=MANIFEST):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / MARKETPLACE).parent.mkdir()
            if catalog is not None:
                (root / MARKETPLACE).write_text(catalog if isinstance(catalog, str) else json.dumps(catalog))
            if manifest is not None:
                (root / PLUGIN).write_text(manifest if isinstance(manifest, str) else json.dumps(manifest))
            return [e for e in check_marketplace(root).errors if 'E012' in e]

    def test_valid(self):
        self.assertEqual(self.check({'name': 'con-mk', 'plugins': [ENTRY]}), [])
        self.assertEqual(self.check({'name': 'con-mk', 'plugins': [ENTRY],
                                     'renames': {'con-old': 'con-mk', 'con-gone': None}}), [])

    def test_invalid(self):
        good = {'name': 'con-mk', 'plugins': [ENTRY]}
        for catalog, manifest, message in (
            (None, MANIFEST, 'cannot read'),
            (good, None, 'cannot read'),
            ('not json', MANIFEST, 'cannot read'),
            ({'plugins': [ENTRY]}, MANIFEST, 'cannot read'),
            ({'name': 'con-mk', 'plugins': {}}, MANIFEST, 'cannot read'),
            ({'name': 'con-mk', 'plugins': [ENTRY], 'renames': []}, MANIFEST, 'cannot read'),
            (good, {'name': 'con-other'}, "name the plugin 'con-mk'"),
            ({'name': 'con-mk', 'plugins': [ENTRY, dict(ENTRY, name='con-two')]}, MANIFEST, 'list only'),
            ({'name': 'con-mk', 'plugins': []}, MANIFEST, 'list only'),
            ({'name': 'con-mk', 'plugins': [dict(ENTRY, name='con-two')]}, MANIFEST, 'name the plugin entry'),
            ({'name': 'con-mk', 'plugins': [dict(ENTRY, source='./plugin')]}, MANIFEST, '"source": "./"'),
            ({'name': 'con-mk', 'plugins': [dict(ENTRY, skills=['./skills/a'])]}, MANIFEST, "remove 'skills'"),
            ({'name': 'con-mk', 'plugins': [dict(ENTRY, dependencies=['x@y'])]}, MANIFEST, "remove 'dependencies'"),
            (good, dict(MANIFEST, skills='./more/'), "remove 'skills' from plugin.json"),
            (good, dict(MANIFEST, version='1.0.0'), "remove 'version' from plugin.json"),
            ({'name': 'con-mk', 'plugins': [dict(ENTRY, description='old')]}, dict(MANIFEST, description='new'),
             'same description'),
            ({'name': 'con-mk', 'plugins': [ENTRY], 'renames': {'con-old': 'con-other'}}, MANIFEST,
             "maps 'con-old' to 'con-other'"),
        ):
            with self.subTest(catalog=catalog, manifest=manifest):
                errors = self.check(catalog, manifest)
                self.assertTrue(any(message in e for e in errors), errors)

    def test_root_components(self):
        for default in ('hooks', '.mcp.json', 'bin'):
            with self.subTest(default=default), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                (root / MARKETPLACE).parent.mkdir()
                (root / MARKETPLACE).write_text(json.dumps({'name': 'con-mk', 'plugins': [ENTRY]}))
                (root / PLUGIN).write_text(json.dumps(MANIFEST))
                (root / default).mkdir()
                errors = check_marketplace(root).errors
                self.assertTrue(any(f"move {default!r}" in e for e in errors), errors)

    def test_repository(self):
        self.assertEqual([e for e in check_marketplace(Path(__file__).resolve().parents[2]).errors], [])


if __name__ == '__main__':
    unittest.main()
