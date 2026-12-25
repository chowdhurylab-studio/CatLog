"""Records whose reaction their paper contradicts show none (sources/reaction_withheld.tsv, products.fill).
python3 tools/test_reaction_withheld.py"""
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import products  # noqa: E402
import site_release  # noqa: E402

FOUND = products.fields({'products': [{'name': 'B', 'chebi': '', 'smiles': '', 'count': 1}], 'reaction': 'A \u2192 B',
                         'products_source': 'rhea', 'rhea_id': 'RHEA:10000', 'rhea_found_by': 'ec', 'products_how': 'Rhea 10000'})


class Withheld(unittest.TestCase):
    def fill(self, found, *records):
        """The records after products.fill, where every route gives `found` and the value id 'aa' is listed."""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'reaction_withheld.tsv'
            path.write_text('row_id\tpmid\tchecked\twhy\naa\t1\t2026-12-23\tthe paper contradicts it\n')
            with mock.patch.multiple(products, WITHHELD=path, find=lambda *a: dict(found), paper_names=lambda out: {}):
                products.fill(list(records), t={'stub': 1})
        return records

    def test_a_listed_record_shows_none_and_says_why(self):
        listed, other = self.fill(FOUND, {'pubmed_id': '1', 'row_ids': ['bb', 'aa']}, {'pubmed_id': '1', 'row_ids': ['cc']})
        self.assertEqual({k: v for k, v in listed.items() if v and k not in ('pubmed_id', 'row_ids')},
                         {'products_reason': 'paper_disagrees',
                          'products_how': 'Rhea 10000; not shown: the paper contradicts it (reaction_withheld.tsv)'})
        self.assertEqual((other['reaction'], other['rhea_id'], other['products_reason']), ('A \u2192 B', 'RHEA:10000', ''))
        self.assertEqual(set(listed), set(other))  # the same fields, so a CSV row has them too

    def test_a_listed_record_without_a_reaction_keeps_its_own_reason(self):
        (w,) = self.fill(products.none('several_reactions', 'two fit'), {'pubmed_id': '1', 'row_ids': ['aa']})
        self.assertEqual((w['products_reason'], w['products_how']), ('several_reactions', 'two fit'))

    def test_the_reason_is_known_where_it_is_read(self):
        self.assertIn('paper_disagrees', products.REASONS)  # tools/recheck.py
        self.assertTrue(any('paper_disagrees (' in str(f) for f in site_release.FIELDS))  # the download's README

    @unittest.skipUnless(products.WITHHELD.exists(), "needs the authors' list sources/reaction_withheld.tsv "
                         '(working data, not in this repository)')
    def test_the_list(self):
        head, *lines = products.WITHHELD.read_text().splitlines()
        self.assertEqual(head.split('\t'), ['row_id', 'pmid', 'checked', 'why'])
        rows = [line.split('\t') for line in lines]
        self.assertEqual([r for r in rows if len(r) != 4 or not re.fullmatch(r'[0-9a-f]{16}', r[0]) or not r[3]], [])
        self.assertEqual(len({r[0] for r in rows}), len(rows))


if __name__ == '__main__':
    unittest.main()
