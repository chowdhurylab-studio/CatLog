#!/usr/bin/env python3
"""The polyprotein EC rule (catlog.uniprot_ec -> poly_kinds, chain_ec) on the names two reviews of 2026-12-06 tried: a
record of a viral polyprotein gets the EC of the chain its name names, of the kind of enzyme it names, or none; never
another chain's or another activity's EC.

    python3 tools/test_chain_ec.py

UniProt's chains come from sequences.chains (cached in enrich/protein_lookups.json; the network on a first run). The
protein's EC list is the union of its chains' ECs, as UniProt lists them for the entry.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'tools'))
sys.argv = ['catlog.py']
import catlog  # noqa: E402
import sequences  # noqa: E402

SARS2, SARS2_1A, SARS1, MERS, E229, OC43 = 'P0DTD1', 'P0DTC1', 'P0C6X7', 'K9N7C7', 'P0C6X1', 'P0C6X6'
HIV1, HIV2, EV, DENV, HCV, TEV, TY1 = 'P04585', 'P04584', 'P03300', 'P29990', 'P27958', 'P04517', 'Q07793'

CASES = [  # (accession, record name, substrate/conditions, expected EC)
    # coronavirus main protease: 3.4.22.69 where UniProt gives nsp5 that EC, else none (never PLpro's 3.4.19.12)
    (SARS2, 'main protease (M^pro, nsp5, 3C-like protease)', '', '3.4.22.69'),
    (SARS2, 'main protease (Mpro)', '', '3.4.22.69'),
    (SARS2, '3C-like protease (3CLpro)', '', '3.4.22.69'),
    (SARS2, 'SARS-CoV-2 Mpro', '', '3.4.22.69'),
    (SARS2, '3CLpro', '', '3.4.22.69'),
    (SARS2, 'Mpro (main protease)', '', '3.4.22.69'),
    (SARS2_1A, 'main protease (M^{pro})', '', '3.4.22.69'),
    (MERS, 'main protease (Mpro)', '', ''),
    (MERS, 'MERS-CoV main protease', '', ''),
    (MERS, 'main protease', '', ''),
    (MERS, 'MERS-CoV 3CLpro', '', ''),
    (MERS, 'Mpro', '', ''),
    (MERS, 'nsp5', '', ''),
    (E229, 'HCoV-229E main protease', '', ''),
    (OC43, 'HCoV-OC43 main protease', '', ''),
    # PLpro and the nsp3 macrodomain
    (SARS2, 'papain-like protease (PLpro)', '', '3.4.19.12'),
    (MERS, 'papain-like protease (PLpro)', '', '3.4.19.12'),
    (SARS2, 'nsp3', '', '3.4.19.12'),
    (SARS2, 'nsp1/2 junction (PLpro)', '', '3.4.19.12'),
    (SARS2, 'nsp3 macrodomain', '', ''),
    (SARS2, 'nsp3 Mac1 domain', '', ''),
    (SARS2, 'nsp3 macro-domain', '', ''),
    (SARS2, 'nsp3 Mac-1', '', ''),
    (SARS2, 'nsp3 Macro1', '', ''),
    (SARS2, 'nsp3 ADRP', '', ''),
    (SARS2, "nsp3 ADP-ribose-1''-phosphatase", '', ''),
    (SARS2, 'nsp3 ADP-ribose phosphatase', '', ''),
    (SARS2, 'nsp3 X domain', '', ''),
    (SARS2, 'SARS-CoV-2 nsp3 macrodomain 1 (Mac1)', '', ''),
    # nsp12: the polymerase, not its capping (NiRAN) activity, unless the name quotes that EC
    (SARS1, 'RNA-dependent RNA polymerase (nsp12/nsp8 complex)', '', '2.7.7.48'),
    (SARS2, 'nsp7/nsp8/nsp12 RdRp', '', '2.7.7.48'),
    (SARS2, 'nsp12 NiRAN', '', ''),
    (SARS2, 'nsp12 NiRAN domain', '', ''),
    (SARS2, 'nsp12 guanylyltransferase', '', ''),
    (SARS2, 'nsp12 nucleotidyltransferase', '', ''),
    (SARS2, 'mRNA guanylyltransferase (nsp12)', '', '2.7.7.50'),
    (SARS2_1A, 'nsp8 polymerase', '', ''),
    (SARS2_1A, 'nsp7/nsp8 RNA polymerase', '', ''),
    (SARS2_1A, 'nsp8 RNA-dependent RNA polymerase', '', ''),
    # nsp13: a DNA or an RNA helicase by what the record says; its RNA 5'-triphosphatase has no EC here
    (SARS2, 'nsp13 helicase', 'dsDNA', '3.6.4.12'),
    (SARS2, 'nsp13 helicase', 'ATP dsDNA fluorescence dequenching', '3.6.4.12'),
    (SARS2, 'nsp13 helicase', 'M13 ssDNA', '3.6.4.12'),
    (SARS2, 'nsp13 helicase', 'poly(U) RNA', '3.6.4.13'),
    (SARS2, 'nsp13 helicase', 'tRNA', '3.6.4.13'),
    (SARS2, 'nsp13 helicase', 'ATP', '3.6.4.12; 3.6.4.13'),
    (SARS2, 'nsp13 helicase', 'DNA-RNA hybrid', '3.6.4.12; 3.6.4.13'),
    (SARS2, 'nsp13 helicase', 'ATP; RNase-free buffer', '3.6.4.12; 3.6.4.13'),
    (SARS2, "nsp13 RNA 5'-triphosphatase", '', ''),
    (SARS2, 'nsp13 RTPase', '', ''),
    # nsp14 does two things: its number alone names neither; nsp15's EC is incomplete
    (SARS2, 'nsp14', '', ''),
    (SARS2, 'nsp14 ExoN', '', ''),
    (SARS2, 'nsp14 exoribonuclease', '', ''),
    (SARS2, 'nsp10/nsp14 ExoN complex', '', ''),
    (SARS2, 'nsp14 N7-methyltransferase', '', '2.1.1.56'),
    (SARS2, "nsp10/nsp16 2'-O-methyltransferase", '', '2.1.1.57'),
    (SARS2, 'Nsp15', '', ''),
    (SARS2, 'nsp1-3 fragment', '', ''),
    # HIV: 'protease' as a modifier, RT and integrase name no protease
    (HIV1, 'HIV-1 protease', '', '3.4.23.16'),
    (HIV1, 'HIV-1 protease (retropepsin)', '', '3.4.23.16'),
    (HIV1, 'HIV-1 RT from a protease-inhibitor resistant isolate', '', ''),
    (HIV1, 'HIV-1 RT (protease cleaved)', '', ''),
    (HIV1, 'HIV-1 RT p66/p51 (protease-cleaved) DNA polymerase', '', ''),
    (HIV1, 'HIV-1 integrase (protease-resistant core)', '', ''),
    (HIV2, 'HIV-2 RT (protease-processed p68/p58)', '', ''),
    # picornavirus, flavivirus, HCV, potyvirus, Ty1
    (EV, 'protein 3CD (protease 3C)', '', '3.4.22.28'),
    (DENV, 'NS2B-NS3 protease', '', '3.4.21.91'),
    (DENV, 'flavivirin', '', '3.4.21.91'),
    (DENV, 'non-structural protein 3 (NS3) ATPase', '', '3.6.1.15; 3.6.4.13'),
    (HCV, 'hepacivirin', '', '3.4.21.98'),
    (HCV, 'NS2 protease', '', ''),
    (HCV, 'NS2-3 autoprotease', '', ''),
    (TEV, 'tobacco etch virus nuclear-inclusion-a endopeptidase (TEV protease)', '', '3.4.22.44'),
    (TEV, 'TEV protease', '', ''),
    (TEV, 'tobacco etch virus protease (TEVp)', '', ''),
    (TY1, 'Ty1 PR', '', ''),
]


def ecs_of(acc):
    return '; '.join(sorted({e for c in sequences.chains(acc) for e in c['ecs']}))


def main():
    bad = []
    for acc, name, context, want in CASES:
        got = catlog.uniprot_ec(ecs_of(acc), acc, name, context)
        if got != want:
            bad.append(f'{acc} {name!r} ({context!r}): {got!r}, expected {want!r}')
    # offline (UniProt's chains unreadable): the 5 Dec answer, one complete EC of the named kind, else none
    real = sequences.chains
    sequences.chains = lambda acc: (_ for _ in ()).throw(RuntimeError('offline'))
    try:
        for acc, name, want in ((SARS2, 'main protease (Mpro)', '3.4.22.69'), (SARS2, 'nsp13 helicase', ''),
                                (MERS, 'main protease (Mpro)', ''), (SARS2, 'nsp12 NiRAN', '')):
            got = catlog.uniprot_ec(ecs_of_cached[acc], acc, name)
            if got != want:
                bad.append(f'offline {acc} {name!r}: {got!r}, expected {want!r}')
    finally:
        sequences.chains = real
    # without the EC name table the export never fails; it only keeps more
    saved_root, saved = catlog.ROOT, dict(catlog._ec_names)
    catlog.ROOT, catlog._ec_names = Path('/nonexistent'), {}
    try:
        got = catlog.uniprot_ec(ecs_of(SARS2), SARS2, 'nsp7/nsp8/nsp12 RdRp')
        if got != '2.7.7.48; 2.7.7.50':
            bad.append(f'no EC names: {got!r}, expected both nsp12 ECs')
    finally:
        catlog.ROOT, catlog._ec_names = saved_root, saved
    sequences.save()
    for line in bad:
        print('FAIL', line)
    print(f'{len(CASES) + 5 - len(bad)} of {len(CASES) + 5} ok')
    return 1 if bad else 0


ecs_of_cached = {}
if __name__ == '__main__':
    for a in (SARS2, MERS):
        ecs_of_cached[a] = ecs_of(a)
    sys.exit(main())
