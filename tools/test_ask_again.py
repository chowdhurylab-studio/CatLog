#!/usr/bin/env python3
"""catlog.py enrich asks again a cached 'none' that a later rule resolves where nothing in the cache tells
structures.refuted_all so (catlog.ASK_AGAIN, ask_again): 11913972's ferricyanide, whose same-paper SABIO-RK compound
2018 is drawn as ChEBI's ferricyanide since its InChI's pieces were refused. Offline: python3 tools/test_ask_again.py"""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import catlog  # noqa: E402
import structures  # noqa: E402

KEY = '11913972|ferricyanide (k3fe(cn)6)'
fails = []
for k, e, want in ((KEY, {'smiles': '', 'id': '', 'route': 'none'}, True),
                   (KEY, {'smiles': 'N#C[Fe-3](C#N)(C#N)(C#N)(C#N)C#N', 'id': 'CHEBI:5020', 'route': 'sabio_paper'}, False),
                   ('1|ferricyanide', {'smiles': '', 'id': '', 'route': 'none'}, False)):
    if catlog.ask_again(k, e) != want:
        fails.append(f'ask_again({k!r}, route {e["route"]}): {not want}, expected {want}')
if (structures.REF / 'sabio_compounds.tsv.gz').exists():  # ... as SABIO-RK compound 2018 now has a structure: ChEBI's
    hit = structures.sabio_structure('2018')
    if not hit or hit.get('id') != 'CHEBI:5020':
        fails.append(f'SABIO-RK compound 2018: {hit and hit.get("id")}, expected CHEBI:5020')
print('\n'.join(fails) or 'OK')
if fails or __name__ == '__main__':  # imported (unittest discover): no exit while every case holds
    sys.exit(1 if fails else 0)
