#!/usr/bin/env python3
"""Offline test: a value dropped as a copy of a row CatLog keeps is not CatLog's error, also when a supplement re-read
words it 'supplement re-read copy' (39090095, 39181884, 31147608 on 2026-12-07 and 39152129 on 2026-12-08 had counted
as errors and read "found it wrong" in the refused file), while a sweep's real error whose reason only mentions a
duplicate later on still counts: python3 tools/test_copy_drop.py
The test runs in a temporary root (catlog's paths are pointed there); the live folder is never written."""
import json, sys, tempfile, unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import catlog  # noqa: E402

PATHS = ('ROOT', 'CATALOG', 'REJECTED', 'BOUNDS', 'LOG', 'LABEL_DROPS')
DROPS = (  # row_id, pmid, why: the first three are copies, the last two errors
    ('a' * 16, '90002001', "supplement re-read copy: Supplementary Table 5 repeats Table 2's L50F line (kept as "
                          + '1' * 16 + ')'),
    ('b' * 16, '90002002', 'supplement re-read copy of accepted row ' + '2' * 16 + ' (same Results sentence)'),
    ('c' * 16, '90002003', 're-read copy of accepted row ' + '3' * 16),
    ('d' * 16, '90002004', 'reprinted: same measurement as PMID 1'),
    ('e' * 16, '90002005', "wrong table row: this line carries another peptide's cells, a duplicate of its row"),
)


class CopyDrop(unittest.TestCase):
    def setUp(self):
        self.saved = {k: getattr(catlog, k) for k in PATHS}
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name).resolve()
        catlog.ROOT = root
        for k, name in (('CATALOG', 'catalog.jsonl'), ('REJECTED', 'rejected.jsonl'), ('BOUNDS', 'bounds.jsonl'),
                        ('LOG', 'log.tsv'), ('LABEL_DROPS', 'organism_label_drops.tsv')):
            setattr(catlog, k, root / name)
        catlog.CATALOG.write_text('')
        catlog.REJECTED.write_text(''.join(json.dumps({'row_id': rid, 'pmid': pmid, 'why': ['audit: ' + why],
                                                       'dropped': '2026-12-08 08:24'}) + '\n' for rid, pmid, why in DROPS))
        catlog.LOG.write_text(''.join(f'2026-12-08 08:24\t{pmid}\tdrop\t{rid}\t{why}\n' for rid, pmid, why in DROPS))

    def tearDown(self):
        for k, v in self.saved.items():
            setattr(catlog, k, v)
        self.tmp.cleanup()

    def test_copies_are_not_errors(self):
        import dbcheck, dbcompare, human_review
        saved = dbcompare.recorded, dbcheck.audit_first
        dbcompare.recorded, dbcheck.audit_first = (lambda *a, **k: {}), (lambda *a, **k: set())
        try:
            e = human_review.catlog_errors()
        finally:
            dbcompare.recorded, dbcheck.audit_first = saved
        self.assertEqual((e['sweep']['values'], e['sweep']['reprinted'], e['sweep']['other']), (2, 1, 1))
        self.assertEqual(e['all']['values'], 2)

    def test_refused_file_calls_copies_copies(self):
        import site_release
        codes = [site_release.refusal(json.loads(line))[1:] for line in catlog.REJECTED.read_text().splitlines()]
        self.assertEqual([c for c, _ in codes], ['copy', 'copy', 'copy', 'reprinted', 'paper_check'])
        self.assertEqual(codes[0][1], 'Stored twice; the other copy stays (value ' + '1' * 16 + ').')
        self.assertEqual(codes[1][1], 'Stored twice; the other copy stays (value ' + '2' * 16 + ').')


if __name__ == '__main__':
    unittest.main()
