"""The printed marker of a not-detected value must stand in its quote (catlog.check, marker_not_in_quote), and a verdict on
such a row names it by its variant, or by the variant the verdict corrects it to (catlog.judge).
Run: python3 tools/test_nd_marker.py"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import catlog


def bad(marker, quote, text=None):
    row = {'enzyme': 'E', 'variant': 'wild type', 'substrate': 'S', 'metric': 'kcat', 'raw_value': marker, 'raw_unit': '',
           'censored': 'not_detected', 'location': 'Table 1', 'quote': quote}
    return catlog.check(row, catlog.squash(text or f'before {quote} after'))[1]


class Marker(unittest.TestCase):
    def test_found(self):
        for marker, quote in (('ND', 'Estradiol | 17β-HSD | Estrone | ND'), ('ND', 'methanol NDa'), ('NA', 'R196A | ^aNA | ^aNA'),
                              ('ND', 'Estradiol | 17β-HSD | Estrone | ND2-b'), ('ND', '(Gly-Pro-4Hyp)_5 | ND4-a | <5'),  # footnote numbers
                              ('ND', 'methanol ND4'), ('No reaction', 'N,N-dimethylglutamate — No reac-    tion6'),
                              ('−', 'D-leucine − 2'), ('0', 'S157A 0 0.4')):
            self.assertEqual(bad(marker, quote), [], (marker, quote))

    def test_not_found(self):
        for marker, quote in (('ND', 'methanol 1.4 22'), ('ND', 'methanol ND1.4'), ('ND', 'methanol ND12-ab'), ('ND', 'methanol ND123'),
                              ('NA', 'in Na2HPO4 buffer'), ('NA', 'with Na2-EDTA'), ('ND', 'the second mutant'), ('−', 'D-leucine 2'),
                              ('no activity', 'had activity'), ('0', 'S157A 10 0.4')):
            self.assertEqual(bad(marker, quote), ['marker_not_in_quote'], (marker, quote))

    def test_quote_that_stops_inside_the_words(self):
        quote = 'Other amino acids (Asp, Pro) were inert'  # 29563907
        self.assertEqual(bad('inert as substrate', quote, quote + ' as substrate. ND, not detected.'), [])
        self.assertEqual(bad('inert as substrate', quote, quote + ' in the assay, and Ile was inert as substrate.'), ['marker_not_in_quote'])
        self.assertEqual(bad('−', 'D-leucine 2', 'D-leucine 2 − 3'), ['marker_not_in_quote'])  # the next cell is not this cell


class Verdict(unittest.TestCase):
    def judged(self, **verdict):
        row = {'enzyme': 'E', 'variant': 'H77A', 'substrate': 'NMN', 'metric': 'kcat', 'raw_value': 'ND', 'raw_unit': '',
               'censored': 'not_detected', 'location': 'Table 1', 'quote': 'H77A ND'}
        v = {'i': 0, 'metric': 'kcat', 'raw_value': 'ND', **verdict}
        kept, rejected = catlog.judge('1', {'doi': 'd', 'title': 't', 'rows': [row]}, {'verdicts': [v]}, 'before h77a nd after', {})
        return [r['variant'] for r in kept], [r['why'][0].split(':')[0] for r in rejected]

    def test_the_variant_a_fix_gives_is_this_row(self):  # 12446641: one H77A/H80A double mutant, read as two single ones
        self.assertEqual(self.judged(verdict='fix', variant='H77A/H80A', fix={'variant': 'H77A/H80A'}), (['H77A/H80A'], []))
        self.assertEqual(self.judged(verdict='confirm', variant='H77A'), (['H77A'], []))

    def test_another_row(self):
        self.assertEqual(self.judged(verdict='confirm', variant='H80A'), ([], ['verifier_stale']))
        self.assertEqual(self.judged(verdict='fix', variant='H80A', fix={'ph': '7.5'}), ([], ['verifier_stale']))


if __name__ == '__main__':
    unittest.main()
