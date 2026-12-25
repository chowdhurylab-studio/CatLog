"""A number whose quote comes from a maths font without a character map ('.' as ':', ',' as ';'), from a font that draws
'.' as '±', or with a table's footnote mark glued on ('0.392-a') is found in it (catlog.check, value_not_in_quote); the
Elsevier converter keeps such a mark apart from the number. Run: python3 tools/test_quote_font.py"""
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import catlog
import elsevier_to_text


def bad(value, quote, ocr=False):
    row = {'enzyme': 'E', 'variant': 'wild type', 'substrate': 'S', 'metric': 'Km', 'raw_value': value, 'raw_unit': 'mM',
           'location': 'Table 1', 'quote': quote}
    head = '## OCR TEXT (scanned article; no structured body in the Elsevier XML)\n' if ocr else ''
    return catlog.check(row, catlog.squash(f'{head}before {quote} after'))[1]


class Font(unittest.TestCase):
    def test_found(self):
        for value, quote in (('0.034', 'NADþ (Km ¼ 0:034 mM) is rarely found in the SDR'),  # 20834176
                             ('1,400 ± 13', 'TgTCEA-b1a   12 \x04 0:23   1;400 \x04 13   120'),  # 23649245
                             ('2.5 ± 0.3', 'pNP–acetate    2:5 \x04 0:3   40:9 \x04 1:2'),  # 15564667
                             ('1.62 × 10^1', 'Wild-type  3  1:62 \x01 10  9.8'),  # 15056909
                             ('2.5 ± 0.2', 'and Km values of 2±5³0±2 mM and 460³20 µM for OPH and'),  # 9531508
                             ('2.6', 'and the true Km(G1P) is calculated as 2±6 mM, 0±2³0±1'),
                             ('0.39', 'Cocaine | 0.392-a | 18.42-a | 0.122-b | –2-b'),  # 9169443
                             ('1680', 'NAD^+ | 0.2 | 16801-a'), ('0.16', 'UDP-GalNAc | | 0.0624-d | | 0.164-e |'),
                             ('700', 'Wild type | +++ | 400 ± 100, 260,2-a7002-b | 190 ± 40, 1102-c'),  # 11943783
                             ('260', 'Wild type | +++ | 400 ± 100, 260,2-a7002-b | 190 ± 40, 1102-c'),
                             ('0.12', 'Z-Phe-Ser-Ala      o.5 2.o       1.8           o.12          o.o7'),  # 4199986
                             ('0.07', 'Z-Phe-Ser-Ala      o.5 2.o       1.8           o.12          o.o7'),
                             ('8.0', '14 6/B 12 6/B 13 8/B 8.o 6/B io 8/A'), ('0.56', 'pH 6.5 (K,,,-O.56 mM)'),
                             ('0.5', 'Km = o.5mM'), ('0.12', 'Gly-Gly  o.12a  1.4b'), ('0.5', 'Glyoxylate II  o.5I  0.35')):
            self.assertEqual(bad(value, quote), [], (value, quote))

    def test_not_found(self):
        for value, quote in (('0.34', 'NADþ (Km ¼ 0:034 mM)'), ('14', 'TgTCEA-b1a 1;400 \x04 13'),  # another number
                             ('1.4', 'enzyme and substrate in a 1:4 ratio'), ('1400', 'compounds 1;400 mM'),  # no such font
                             ('1.62', 'Wild-type 3 1:26 \x01 10'),
                             ('2.5', 'Wild type | 2 ± 5 | 10^³'), ('25', 'Km values of 2±5³0±2 mM'),
                             ('0.5', 'was dissolved in Tris-HCO.5 mM'), ('10', 'no.1 and no.2'), ('0.3', 'Cocaine | 0.392-a'), ('16', 'NAD^+ | 0.2 | 16801-a'), ('1', 'residues 12-250')):
            self.assertEqual(bad(value, quote), ['value_not_in_quote'], (value, quote))



class OcrDigits(unittest.TestCase):
    """In a scanned article's OCR text a digit of a number may be printed as o/O (0) or i/l/I (1); elsewhere it is not."""
    def test_found(self):
        for value, quote in (('1800', 'D-Alanine           18oo  4ioo  18o    33 12.2  o.o68'),  # NP4CE0624E
                             ('4100', 'D-Alanine           18oo  4ioo  18o    33 12.2  o.o68'),
                             ('1340', 'D-Proline           17oo  96oo  420   i34o  37.o  0.088'),
                             ('2900', 'D-Valine            14oo  29o0  17o    270  lO.8  o.065'),
                             ('10.4', 'Brassica napus cv. Line I0.4      100            n.d.'),  # NP46B47F10
                             ('7.1', '7.o 8/A 7-7 91A 6.5 9/A (7.I)'), ('18', 'i8 8/B 25 8/A (22)')):  # 5816010
            self.assertEqual(bad(value, quote, ocr=True), [], (value, quote))

    def test_not_found(self):
        for value, quote in (('20', 'Catalase | H_2O_2 | K_m (mM) | 2.0 ± 0.5'), ('20', 'kcat 2.0 s^-1 in D_2O'),  # formulas
                             ('51', 'β5i (LMP-7): kcat/Km 5.1 × 10^4'), ('1305', 'the ΔI305 mutant'),  # a Greek letter
                             ('110', 'the mutant I10A and Ile10'), ('11', 'cell line II and Table I'), ('100', 'Ioo, ooI'),
                             ('1010', 'Lys10 and oil 10'), ('118', 'pH 7.5 i 18 mM'), ('101', '10l0'), ('104', '10^{lo4}')):
            self.assertEqual(bad(value, quote, ocr=True), ['value_not_in_quote'], (value, quote))
        for value, quote in (('1800', 'D-Alanine 18oo 4ioo'), ('10.4', 'Line I0.4 100'), ('1.4', 'Nudt1 | l.4×10^{−4}')):
            self.assertEqual(bad(value, quote), ['value_not_in_quote'], (value, quote))  # not an OCR text

class Mark(unittest.TestCase):
    def cell(self, xml):
        return elsevier_to_text.inline(ET.fromstring(f'<entry xmlns:ce="ce">{xml}</entry>'))

    def test_mark_stays_apart(self):
        for xml, text in (('0.39<cross-ref id="c1" refid="tbl2fn1">2-a</cross-ref>', '0.39^{2-a}'),
                          ('260,<cross-ref refid="tbl2fn1">2-a</cross-ref>700<cross-ref refid="tbl2fn2">2-b</cross-ref>',
                           '260,^{2-a}700^{2-b}'),
                          ('5 ± 1<ce:cross-ref refid="TFN-b"><ce:sup>b</ce:sup></ce:cross-ref>', '5 ± 1^b'),
                          ('as before (<cross-ref refid="bib12">12</cross-ref>)', 'as before (12)')):
            self.assertEqual(self.cell(xml), text)


if __name__ == '__main__':
    unittest.main()
