"""A censored row's printed sign decides its kind (catlog.check, censored_sign_mismatch; the reader's label never does),
also where the cell names its constant before the sign ('K_m ⩾ 0.4 mM', 16806948) or gives the bound in words
('At least ~ 2', 23061549; 'Upper limit 0.002', 8276829), and bound_of reads the number after it.
Run: python3 tools/test_bound_sign.py"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import catlog


def sign(raw):
    return catlog.SIGN_OF(catlog.clean(raw))


def checked(raw, cens, metric='Km', unit='mM'):
    quote = f'S | {raw}'
    row = {'enzyme': 'E', 'variant': 'wild type', 'substrate': 'S', 'metric': metric, 'raw_value': raw, 'raw_unit': unit,
           'censored': cens, 'location': 'Table 1', 'quote': quote}
    return catlog.check(row, catlog.squash(f'before {quote} after'))


class Sign(unittest.TestCase):
    def test_sign_first(self):  # unchanged
        for raw, kind in (('< 0.01', '<'), ('⩾400', '>'), ('≫12', '>'), ('less than 5', '<'), ('lower than 2', '<'),
                          ('more than 50', '>'), ('up to 3', '<')):
            self.assertEqual(sign(raw), kind, raw)

    def test_constant_named_first(self):
        for raw, kind in (('K_m ⩾ 0.4 mM', '>'), ('K_m ⩾ 0.5', '>'), ('Km > 50', '>'), ('kcat < 0.01', '<'),
                          ('k_cat/K_m < 10', '<'), ('(K_M ≥ 2)', '>'), ('K_{m} ≤ 0.02', '<'), ('Km(app) > 5', '>')):
            self.assertEqual(sign(raw), kind, raw)

    def test_words(self):
        for raw, kind in (('At least ~ 2', '>'), ('at most 0.1', '<'), ('Upper limit 0.002 ± 0.001', '<'),
                          ('lower limit 5', '>')):
            self.assertEqual(sign(raw), kind, raw)

    def test_no_sign(self):  # another constant's name, or no sign: no kind, so a censored label is refused
        for raw in ('K_m 0.4', '0.4', 'Kd > 5', 'Ki < 3', 'K_{0.5} > 2', 'S0.5 > 1', 'approximately 2'):
            self.assertEqual(sign(raw), '', raw)


class Check(unittest.TestCase):
    def test_named_bound_is_kept_with_its_number(self):
        norm, bad = checked('K_m ⩾ 0.4 mM', '>')
        self.assertEqual(bad, [])
        self.assertEqual((norm['censored'], norm['bound'], norm['unit']), ('>', 0.4, 'mM'))
        norm, bad = checked('k_cat/K_m < 10^3', '<', 'kcat/Km', 'M^-1 s^-1')
        self.assertEqual(bad, [])
        self.assertEqual(norm['bound'], 1.0)  # 10^3 M^-1 s^-1, not 10
        norm, bad = checked('At least ~ 2', '>')
        self.assertEqual((bad, norm['bound']), ([], 2.0))

    def test_label_against_the_printed_sign(self):
        self.assertEqual([b.split(':')[0] for b in checked('K_m ⩾ 0.4 mM', '<')[1]], ['censored_sign_mismatch'])
        self.assertEqual([b.split(':')[0] for b in checked('Kd > 5', '>')[1]], ['censored_sign_mismatch'])


class BelowZero(unittest.TestCase):  # a printed condition below zero is kept (catlog.check, below_zero)
    def temperature(self, t, text):
        row = {'enzyme': 'E', 'variant': 'wild type', 'substrate': 'S', 'metric': 'Km', 'raw_value': '43', 'raw_unit': 'µM',
               'location': 'Table 2', 'quote': 'S | 43', 'temperature_C': t}
        norm, bad = catlog.check(row, catlog.squash(f'{text} S | 43'))
        return bad, norm.get('temperature_C', t)

    def test_kept(self):
        for t, text in ((-1, 'assays at ⫺1, 9, and 19°C'), (-19, 'in 70% methanol at 0 and -19 "C'), (-1, 'at −1 °C'),
                        (-2.5, 'at -2.5 °C'), (-19, 'at -19.0 °C'), (25, 'at 25 °C')):
            self.assertEqual(self.temperature(t, text), ([], t), (t, text))

    def test_left_empty(self):  # the number without its minus, or part of a range, is not the printed temperature
        for t, text in ((-1, 'at 1 °C'), (-19, 'between 4-19 °C'), (-1, 'at -10 °C'), (-19, 'at -19.5 °C')):
            self.assertEqual(self.temperature(t, text), ([], None), (t, text))


if __name__ == '__main__':
    unittest.main()
