#!/usr/bin/env python3
"""sequences.transferred_to when ExPASy's ENZYME does not answer: the first lookup fails after its tries, the next ones at
once, nothing is cached, and it is asked again 10 minutes later (2026-12-22: each lookup took 4 minutes).

    python3 tools/test_enzyme_down.py
"""
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sequences  # noqa: E402


class EnzymeDown(unittest.TestCase):
    def test_a_silent_server_is_asked_once(self):
        asked, clock = [], [1000.0]

        def get(url, gap=0.25, timeout=60):
            asked.append(url)
            if clock[0] < 1500:
                raise RuntimeError(f'lookup failed: {url}')
            return b'ID   1.1.1.90\nDE   Transferred entry: 1.1.1.2.\n'
        with mock.patch.object(sequences, '_get', get), mock.patch.object(sequences, '_lookups', {}), \
                mock.patch.object(sequences, '_enzyme_down', [0.0]), mock.patch.object(sequences, 'save'), \
                mock.patch.object(sequences.time, 'time', lambda: clock[0]):
            for ec in ('1.1.1.90', '1.1.1.91', '1.1.1.90'):
                self.assertRaises(RuntimeError, sequences.transferred_to, ec)
            self.assertEqual(len(asked), 1)
            self.assertEqual(sequences._lookups.get('ec_moved', {}), {})
            clock[0] += 601  # ENZYME answers again
            self.assertEqual(sequences.transferred_to('1.1.1.90'), ['1.1.1.2'])
            self.assertEqual(sequences.transferred_to('1.1.1.90'), ['1.1.1.2'])  # cached
            self.assertEqual(len(asked), 2)


if __name__ == '__main__':
    unittest.main()
