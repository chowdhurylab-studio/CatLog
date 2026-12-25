"""catlog.construct_spec reads a span the construct names as removed as removed (2026-12-09: 'signal peptide (residues
1-29) excluded' had been stored as the measured construct, so those records held the removed piece as their sequence),
and keeps the spans that are the measured construct. Offline. Usage: python3 tools/test_construct_span.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import catlog  # noqa: E402

# (construct field, expected (start, end), or None for no construct of this enzyme)
CASES = [
    # removed N-terminal spans: the construct starts after them (end = UniProt's)
    ('KPC_{30-293}: signal peptide (residues 1-29) excluded, expressed in E. coli BL21 from pET28a', (30, None)),
    ('GmATPSΔ48: lacking the plastid localization sequence (residues 1-48), N-terminal hexahistidine tag', (49, None)),
    ('N-terminal truncation of residues 1-19 with a modified new N terminus, C-terminal 4x histidine tag', (20, None)),
    ('human IYD lacking its N-terminal transmembrane sequence (residues 2–31), expressed as a SUMO fusion', (32, None)),
    ('mature OtIDH without the mitochondrial-targeting peptide (MTP, residues 1-19 removed), N-terminal His6-tag', (20, None)),
    ('lacking the mitochondrial peptide sequence (amino acids 1-47)', (48, None)),
    ('soluble catalytic domain from residue 50 (residues 1-49, cytoplasmic tail and transmembrane region, removed at '
     'the PstI site), N-terminally His6-tagged (pET-28b(+))', (50, None)),
    ('N-terminally truncated (residues 1-49, signal peptide and additional N-terminal region, removed); N-terminal '
     'His5-tag retained', (50, None)),
    # a removed C-terminal piece, a start the paper does not state: unread
    ('ΔTmTrWSD5: codon-optimized, lacking the predicted C-terminal transmembrane region (residues 472-494), '
     'C-terminally His6-tagged', (None, None)),
    ('N-terminally truncated (signal peptide residues 1-20 plus an additional N-terminal region removed; start residue '
     'of the assayed construct not stated)', (None, None)),
    # a removed piece that is not N-terminal: the span cannot be read (sequence left blank with the reason)
    ('TAT signal peptide deleted; Met-rich loop (residues 329-352) deleted', (None, None)),
    ('C-terminal truncation stop at I407 (residues 407-428 removed), assayed in E. coli lysate', (None, None)),
    # a leader the construct replaced; two spans fused with '+' or a linker are no one UniProt span
    ('N-terminal His6 and linker (MGSSHHHHHHSSGLVPRGSHM) in place of the predicted signal sequence (residues 1-21)',
     (22, None)),
    ('soluble secreted form: rat CPE residues 1-42 (signal sequence and proregion) + six His residues + human ECE-2b '
     'residues 81-766; expressed in Sf9 cells', (None, None)),
    ('C fragment: signal peptide, residues 1-4 of mature ACE, Pro-Trp linker, residues 572-1277 (no N domain)', (None, None)),
    ('single-chain fusion: NS4A residues 21-34 joined by an RGGP linker to NS3 protease residues 2-181, C-terminal GS(H)6 '
     'tag', (None, None)),
    # complexes are not fusions; a leader named beside the kept span is not the span
    ('NatC complex: Naa30ΔC17 (residues 1-159) + full-length Naa35 (residues 1-733) + Naa38ΔC11 (residues 1-77)', (1, 159)),
    ('USP1 residues 21-785, N-terminal His-tag (Methods also list G670A + G671A), co-purified with UAF1 residues 9-677', None),
    ('nΔ150 KDM1A, residues 151-852, N-terminal His6 tag with thrombin site (pET-15b), in complex with CoREST-Linker '
     '(CoREST residues 308-440)', (151, 852)),
    ('C-terminally truncated ACE (stop codon at Trp-1231): signal peptide plus residues 1-1230 of the mature protein; '
     'secreted', (1, 1230)),
    # a co-expressed partner's truncation is not this enzyme's; a retained or included leader is part of the whole chain
    ('full-length ChoM2 including the putative signal peptide (residues 1-23); His6-tagged, recombinant', None),
    ('C-terminal His6-tagged, coexpressed with tPAD1 (untagged, residues 1-58 deleted) in E. coli BL21(DE3)', None),
    ('precursor prLysOX with the 77-residue N-terminal propeptide (residues 1-77) retained; recombinant', None),
    # spans that are the measured construct stay
    ('N-terminal His6 tag, C terminus truncated after residue E392 (residues 1-392)', (1, 392)),
    ('lacking the C-terminal 10 residues (residues 1-240 of the 250-residue ORF); GST fusion (pGEX-2T)', (1, 240)),
    ('residues 1-182 expressed (C-terminal Ser183-Arg188 deleted)', (1, 182)),
    ('Naa30ΔC17 (residues 1-159)', (1, 159)),
    ('mature CpdB, amino acids 20-647', (20, 647)),
    ('expressed without its signal peptide (residues 23-400)', (23, 400)),
    ('mature sGUS, residues 26-527 (signal peptide removed; cleavage between Gly25 and Glu26), recombinant', (26, 527)),
    ('kinase domain residues 1-366 (PPIP5K2KD), expressed in E. coli; MBP and His6 tags removed by TEV protease', (1, 366)),
    ('residues 1-305 (C-terminal His6-tag removed by thrombin)', (1, 305)),
    ('residues 1–95 (C-terminal residues 96–99 deleted)', (1, 95)),
    ('residues 20-408 (codon-optimised gene excluding signal peptide), C-terminal 6xHis-tag (myc-tagged or myc-less '
     'construct not stated), expressed in Pichia pastoris', (20, 408)),
]


def main():
    bad = []
    for text, want in CASES:
        spec = catlog.construct_spec({'construct': text})
        got = None if spec is None else (spec['start'], spec['end'])
        if got != want:
            bad.append(f'{text[:70]!r}: got {got}, want {want}')
    # an older row states the construct in its conditions, not in `construct`
    spec = catlog.construct_spec({'conditions': 'recombinant; N-terminal truncation of residues 1-19; pH 7.5'})
    if (spec or {}).get('start') != 20:
        bad.append(f'conditions segment: got {spec}, want start 20')
    print('\n'.join(bad) or f'ok: {len(CASES) + 1} construct texts read as expected')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
