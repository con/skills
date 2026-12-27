"""Unit tests for render_credit.py. Run with: python3 -m unittest discover -s tests -v"""

import sys
import unittest
import xml.dom.minidom
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_DIR))

import render_credit as rc  # noqa: E402

CREDIT = {
    "byline": ["jwodder", "yarikoptic"],
    "contributors": {
        "jwodder": {"roles": ["Software"]},
        "yarikoptic": {
            "corresponding": True,
            "roles": ["Software", {"role": "Supervision", "degree": "lead"}],
        },
    },
}
TRIBUTORS = {
    "jwodder": {"name": "John T. Wodder II"},
    "yarikoptic": {
        "name": "Yaroslav O. Halchenko",
        "email": "yoh@example.org",
        "orcid": "0000-0003-3456-2493",
    },
}


def contributors():
    return rc.build_contributors(CREDIT, TRIBUTORS)


class TestInitials(unittest.TestCase):
    def test_plain_name(self):
        self.assertEqual(rc.derive_initials("Yaroslav O. Halchenko"), "Y.O.H.")

    def test_suffix_is_not_an_initial(self):
        for name, initials in [
            ("John T. Wodder II", "J.T.W."),
            ("Jane Doe, Jr.", "J.D."),
            ("Joe Bloggs Sr", "J.B."),
            ("Ann Lee III", "A.L."),
            ("John Smith jr.", "J.S."),
        ]:
            with self.subTest(name=name):
                self.assertEqual(rc.derive_initials(name), initials)

    def test_suffix_only_at_the_end_of_a_name(self):
        self.assertEqual(rc.derive_initials("John II Smith"), "J.I.S.")
        self.assertEqual(rc.derive_initials("II"), "I.")


class TestProse(unittest.TestCase):
    def test_no_doubled_period_after_initials(self):
        out = rc.render_prose(contributors(), {"group_by": "byrole"}, "text")
        self.assertNotIn("..", out)
        self.assertTrue(out.endswith("."))

    def test_byrole_sentences(self):
        out = rc.render_prose(contributors(), {"group_by": "byrole"}, "text")
        self.assertEqual(
            out, "Software: J.T.W. and Y.O.H. Supervision: Y.O.H. (lead).")

    def test_fullname_sentence_gets_period(self):
        out = rc.render_prose(
            contributors(), {"group_by": "byauthor", "authors_as": "fullname"}, "text")
        self.assertEqual(
            out,
            "John T. Wodder II: Software. "
            "Yaroslav O. Halchenko: Software and Supervision (lead).")


class TestDegree(unittest.TestCase):
    def test_unknown_degree_is_rejected(self):
        credit = {"contributors": {"jd": {"roles": [
            {"role": "Software", "degree": "primary"}]}}}
        with self.assertRaisesRegex(ValueError, "unknown degree 'primary'"):
            rc.build_contributors(credit, {})


class TestJats(unittest.TestCase):
    def setUp(self):
        out = rc.render_jats(contributors())
        self.dom = xml.dom.minidom.parseString(out)
        self.contribs = self.dom.getElementsByTagName("contrib")

    def text(self, contrib, tag):
        nodes = contrib.getElementsByTagName(tag)
        return nodes[0].firstChild.data if nodes else None

    def test_suffix_goes_to_suffix_element(self):
        wodder = self.contribs[0]
        self.assertEqual(self.text(wodder, "given-names"), "John T.")
        self.assertEqual(self.text(wodder, "surname"), "Wodder")
        self.assertEqual(self.text(wodder, "suffix"), "II")

    def test_name_without_suffix(self):
        halchenko = self.contribs[1]
        self.assertEqual(self.text(halchenko, "given-names"), "Yaroslav O.")
        self.assertEqual(self.text(halchenko, "surname"), "Halchenko")
        self.assertIsNone(self.text(halchenko, "suffix"))

    def test_comma_before_suffix_and_stray_whitespace(self):
        credit = {"byline": ["jd"], "contributors": {"jd": {"roles": ["Software"]}}}
        out = rc.render_jats(rc.build_contributors(
            credit, {"jd": {"name": "Jane Doe, Jr. "}}))
        doe = xml.dom.minidom.parseString(out).getElementsByTagName("contrib")[0]
        self.assertEqual(self.text(doe, "given-names"), "Jane")
        self.assertEqual(self.text(doe, "surname"), "Doe")
        self.assertEqual(self.text(doe, "suffix"), "Jr.")

    def test_contrib_id_comes_before_the_name(self):
        children = [n.tagName for n in self.contribs[1].childNodes
                    if n.nodeType == n.ELEMENT_NODE]
        self.assertEqual(children[:3], ["contrib-id", "string-name", "email"])

    def test_degree_contribution_attribute(self):
        roles = self.contribs[1].getElementsByTagName("role")
        self.assertEqual(
            [r.getAttribute("degree-contribution") for r in roles], ["", "lead"])
        self.assertFalse(any(r.hasAttribute("specific-use") for r in roles))

    def test_corresponding_author_email(self):
        self.assertEqual(self.contribs[1].getAttribute("corresp"), "yes")
        self.assertEqual(self.text(self.contribs[1], "email"), "yoh@example.org")
        self.assertIsNone(self.text(self.contribs[0], "email"))


if __name__ == "__main__":
    unittest.main()
