"""Tag names, the choice of tags to create, and refusal of manifests APM could not match."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from skill_common import version_tag
from tag_skills import missing_tags, wanted_tags


def collection(root: Path, manifests: dict[str, str]) -> Path:
    for directory, manifest in manifests.items():
        skill = root / 'skills' / directory
        skill.mkdir(parents=True)
        (skill / 'SKILL.md').write_text('')
        (skill / 'apm.yml').write_text(manifest)
    return root


class TagTests(unittest.TestCase):
    def test_tag_name(self):
        self.assertEqual(version_tag('suggest-skill-fixes', '0.2.0'), 'suggest-skill-fixes--v0.2.0')

    def test_only_untagged_versions_are_created(self):
        with tempfile.TemporaryDirectory() as directory:
            root = collection(Path(directory), {'one': 'name: one\nversion: "0.2.0"\n',
                                                'two': 'name: two\nversion: "1.0.1"\n'})
            wanted = wanted_tags(root)
        self.assertEqual(wanted, ['one--v0.2.0', 'two--v1.0.1'])
        # An older version's tag, another skill's tag and the old repository-wide
        # tag do not stand in for a missing one; an existing tag is not repeated.
        existing = {'one--v0.2.0', 'two--v1.0.0', '0.20261015.0'}
        self.assertEqual(missing_tags(wanted, existing), ['two--v1.0.1'])
        self.assertEqual(missing_tags(wanted, set(wanted)), [])

    def test_unmatchable_manifests_are_refused(self):
        for manifest in ('name: other\nversion: "0.1.0"\n', 'name: one\nversion: 0.1\n',
                         'name: one\nversion: "0.1"\n', 'name: one\nversion: "v0.1.0"\n',
                         'name: one\nversion: "0.1.0-rc1"\n', 'name: one\n'):
            with self.subTest(manifest=manifest), tempfile.TemporaryDirectory() as directory:
                with self.assertRaises(ValueError):
                    wanted_tags(collection(Path(directory), {'one': manifest}))


if __name__ == '__main__':
    unittest.main()
