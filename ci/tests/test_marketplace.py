"""The Claude Code marketplace must publish every skill in exactly one plugin, and in the all-in-one."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from validate_skills import MARKETPLACE, check_marketplace


class MarketplaceTests(unittest.TestCase):
    def check(self, plugins, skills=('a', 'b'), depends=None, everything=None):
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
                text = plugins if isinstance(plugins, str) else json.dumps({'name': 'con-mk', 'plugins': (
                    [everything or {'name': 'con-mk', 'strict': False,
                                    'skills': [f'./skills/{s}' for s in skills]}] + plugins
                    if isinstance(plugins, list) else plugins)})
                (root / MARKETPLACE).write_text(text)
            return [e for e in check_marketplace(root).errors if 'E012' in e]

    def test_valid(self):
        self.assertEqual(self.check([
            {'name': 'con-one', 'strict': False, 'skills': ['./skills/a']},
            {'name': 'con-two', 'strict': False, 'skills': ['./skills/b'],
             'dependencies': ['con-one@con-mk', 'x@other']},
        ]), [])

    def test_invalid(self):
        both = ['./skills/a', './skills/b']
        for plugins, message in (
            (None, 'cannot read'),
            ('not json', 'cannot read'),
            ('{"plugins": []}', 'cannot read'),
            ({'name': 'one'}, 'cannot read'),
            ('{"name": "con-mk", "plugins": [{"name": "con-one", "strict": false, '
             '"skills": ["./skills/a", "./skills/b"]}]}', "add the all-in-one plugin 'con-mk'"),
            ([{'skills': both}], 'cannot read'),
            ([{'name': 'one', 'skills': both}, {'name': 'one', 'skills': []}], 'more than once'),
            ([{'name': 'one', 'skills': ['./skills/a']}], "'b' is in 0 plugins"),
            ([{'name': 'one', 'skills': both}, {'name': 'two', 'skills': ['./skills/b']}],
             "'b' is in 2 plugins"),
            ([{'name': 'one', 'skills': both + ['./skills/c']}], "lists './skills/c'"),
            ([{'name': 'one', 'skills': ['./skills/a', 'skills/b']}], "lists 'skills/b'"),
            ([{'name': 'one', 'skills': './skills/'}], 'as lists'),
            ([{'name': 'one', 'skills': both, 'dependencies': ['two@con-mk']}], "depends on 'two@con-mk'"),
            ([{'name': 'one', 'skills': both, 'dependencies': ['one@con-mk']}], "depends on 'one@con-mk'"),
            ([{'name': 'one', 'skills': both, 'dependencies': ['@con-mk']}], "depends on '@con-mk'"),
            ([{'name': 'one', 'skills': ['./skills/a']}, {'name': 'two', 'skills': ['./skills/b'],
              'dependencies': ['one']}], "write it as 'one@con-mk'"),
            ([{'name': ['one'], 'skills': both}], 'string name'),
            ([{'name': 'one', 'skills': both}], "must start with 'con-'"),
            ([{'name': 'con-one', 'skills': both}], '"strict": false'),
            ([{'name': 'con-one', 'strict': True, 'skills': both}], '"strict": false'),
            ([{'name': 'con-one', 'strict': 'false', 'skills': both}], '"strict": false'),
        ):
            with self.subTest(plugins=plugins):
                errors = self.check(plugins)
                self.assertTrue(any(message in e for e in errors), errors)

    def test_all_in_one(self):
        one = [{'name': 'con-one', 'strict': False, 'skills': ['./skills/a', './skills/b']}]
        partial = {'name': 'con-mk', 'strict': False, 'skills': ['./skills/a']}
        errors = self.check(one, everything=partial)
        self.assertTrue(any("'con-mk' lacks b" in e for e in errors), errors)
        self.assertFalse(any("in 2 plugins" in e for e in errors), errors)
        dependent = dict(partial, skills=['./skills/a', './skills/b'], dependencies=['con-one@con-mk'])
        errors = self.check(one, everything=dependent)
        self.assertTrue(any('give it no dependencies' in e for e in errors), errors)

    def test_apm_dependencies_across_plugins(self):
        split = [{'name': 'con-one', 'strict': False, 'skills': ['./skills/a']},
                 {'name': 'con-two', 'strict': False, 'skills': ['./skills/b']}]
        errors = self.check(split, depends={'b': ['a']})
        self.assertTrue(any("add 'con-one' to 'con-two'" in e for e in errors), errors)
        split[1]['dependencies'] = ['con-one']
        errors = self.check(split, depends={'b': ['a']})
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("write it as 'con-one@con-mk'", errors[0])
        split[1]['dependencies'] = ['con-one@con-mk']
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
