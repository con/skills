"""The Claude Code marketplace must publish every skill in exactly one plugin."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from validate_skills import MARKETPLACE, check_marketplace


class MarketplaceTests(unittest.TestCase):
    def check_named(self, marketplace, plugins):
        return self.check(json.dumps({'name': marketplace, 'plugins': plugins}))

    def check(self, plugins, skills=('a', 'b'), depends=None):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for skill in skills:
                (root / 'skills' / skill).mkdir(parents=True)
                (root / 'skills' / skill / 'SKILL.md').write_text('')
            for skill, needed in (depends or {}).items():
                (root / 'skills' / skill / 'apm.yml').write_text(json.dumps(
                    {'name': skill, 'dependencies': {'apm': [{'path': f'../{n}'} for n in needed]}}))
            if plugins is not None:
                (root / MARKETPLACE).parent.mkdir()
                text = plugins if isinstance(plugins, str) else json.dumps({'name': 'mk', 'plugins': plugins})
                (root / MARKETPLACE).write_text(text)
            return [e for e in check_marketplace(root).errors if 'E012' in e]

    def test_valid(self):
        self.assertEqual(self.check([
            {'name': 'con-one', 'strict': False, 'skills': ['./skills/a']},
            {'name': 'con-two', 'strict': False, 'skills': ['./skills/b'],
             'dependencies': ['con-one@mk', 'x@other']},
        ]), [])

    def test_invalid(self):
        both = ['./skills/a', './skills/b']
        for plugins, message in (
            (None, 'cannot read'),
            ('not json', 'cannot read'),
            ('{"plugins": []}', 'cannot read'),
            ({'name': 'one'}, 'cannot read'),
            ([{'skills': both}], 'cannot read'),
            ([{'name': 'one', 'skills': both}, {'name': 'one', 'skills': []}], 'more than once'),
            ([{'name': 'one', 'skills': ['./skills/a']}], "'b' is in 0 plugins"),
            ([{'name': 'one', 'skills': both}, {'name': 'two', 'skills': ['./skills/b']}],
             "'b' is in 2 plugins"),
            ([{'name': 'one', 'skills': both + ['./skills/c']}], "lists './skills/c'"),
            ([{'name': 'one', 'skills': ['./skills/a', 'skills/b']}], "lists 'skills/b'"),
            ([{'name': 'one', 'skills': './skills/'}], 'as lists'),
            ([{'name': 'one', 'skills': both, 'dependencies': ['two@mk']}], "depends on 'two@mk'"),
            ([{'name': 'one', 'skills': both, 'dependencies': ['one@mk']}], "depends on 'one@mk'"),
            ([{'name': 'one', 'skills': both, 'dependencies': ['@mk']}], "depends on '@mk'"),
            ([{'name': 'one', 'skills': ['./skills/a']}, {'name': 'two', 'skills': ['./skills/b'],
              'dependencies': ['one']}], "write it as 'one@mk'"),
            ([{'name': ['one'], 'skills': both}], 'string name'),
            ([{'name': 'one', 'skills': both}], "must start with 'con-'"),
            ([{'name': 'con-one', 'skills': both}], '"strict": false'),
            ([{'name': 'con-one', 'strict': True, 'skills': both}], '"strict": false'),
            ([{'name': 'con-one', 'strict': 'false', 'skills': both}], '"strict": false'),
        ):
            with self.subTest(plugins=plugins):
                errors = self.check(plugins)
                self.assertTrue(any(message in e for e in errors), errors)

    def test_umbrella(self):
        split = [{'name': 'con-one', 'strict': False, 'skills': ['./skills/a']},
                 {'name': 'con-two', 'strict': False, 'skills': ['./skills/b']}]
        both = ['./skills/a', './skills/b']
        umbrella = {'name': 'con-mk', 'strict': False, 'skills': both}
        self.assertEqual(self.check_named('con-mk', [umbrella] + split), [])
        errors = self.check_named('con-mk', [dict(umbrella, skills=['./skills/a'])] + split)
        self.assertTrue(any("does not list './skills/b'" in e for e in errors), errors)
        errors = self.check_named('con-mk', [dict(umbrella, dependencies=['con-one@con-mk'])] + split)
        self.assertTrue(any('give it no dependencies' in e for e in errors), errors)
        errors = self.check_named('con-mk', [umbrella, split[0]])
        self.assertTrue(any("'b' is in 0 plugins" in e for e in errors), errors)

    def test_apm_dependencies_across_plugins(self):
        split = [{'name': 'con-one', 'strict': False, 'skills': ['./skills/a']},
                 {'name': 'con-two', 'strict': False, 'skills': ['./skills/b']}]
        errors = self.check(split, depends={'b': ['a']})
        self.assertTrue(any("add 'con-one' to 'con-two'" in e for e in errors), errors)
        split[1]['dependencies'] = ['con-one']
        errors = self.check(split, depends={'b': ['a']})
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("write it as 'con-one@mk'", errors[0])
        split[1]['dependencies'] = ['con-one@mk']
        self.assertEqual(self.check(split, depends={'b': ['a']}), [])
        together = [{'name': 'con-one', 'strict': False, 'skills': ['./skills/a', './skills/b']}]
        self.assertEqual(self.check(together, depends={'b': ['a']}), [])

    def test_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            (Path(directory) / MARKETPLACE).mkdir(parents=True)
            errors = check_marketplace(Path(directory)).errors
            self.assertTrue(any('cannot read' in e for e in errors), errors)


if __name__ == '__main__':
    unittest.main()
