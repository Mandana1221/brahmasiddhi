# Bhāṭṭadīpikā (Khaṇḍadeva) — KH text, adhyāya 1–3

Source: *Bhāṭṭadīpikā*, prathamaṃ sampuṭam, ed. Maṇḍana Miśra / Sampannārāyaṇācārya,
Rashtriya Sanskrit Sansthan (photo-reprint of the Mysore edition), printed pp. 1–351
(1.1–3.4). Built automatically from machine OCR (MITRA OCR / Gemini), then partially corrected by
automatic collation with the GRETIL e-text (Bombay ed. 1921–22, 1.2–3.3). **Not fully proofread.**

| File | Contents |
|---|---|
| `bhattadipika_KH.txt` | Jaiminisūtra (`SU:`) + Bhāṭṭadīpikā, Kyoto-Harvard |
| `bhattadipika_full_KH.txt` | also Raṅganātha's Sārabodhinī (`SB:`), Dīpikā (`BhD:`), editor's footnotes (`FN[p.N]:`) |
| `bhattadipika_full_deva.txt` | the same as the full file, in Devanāgarī |

| `proofreading_log.tsv` | every correction made by the collation (OCR → corrected, with context) |
| `proofreading_review.tsv` | discrepancies left unchanged (OCR form not attested in GRETIL) — to be checked against the print |
| `relabel_log.tsv` | paragraphs whose label (SU/SB/BhD) was changed by the collation |

Markers: `[p.N]` = start of printed page N; `# A.P` = adhyāya.pāda; `## A.P.n` = adhikaraṇa n.

Notes
- Where a page had two OCR versions, they were aligned word by word and the more
  plausible form chosen automatically.
- Line-end hyphens were joined; running heads and signature marks removed.
- Sūtra / Sārabodhinī / Dīpikā are separated automatically (gloss ends at `|| n ||` of the
  last sūtra); occasional mislabelling is possible. Adhikaraṇa numbers misread by OCR
  (e.g. `(१)` for `(९)`) were corrected from the sequence.
- Quotation marks are rendered `"`; `'` is avagraha only.
- The Prabhāvalī of Śambhubhaṭṭa is not in this edition; see `prabhavali_KH.txt` (from GRETIL) below.

Collation with GRETIL (1.2–3.3 only; GRETIL lacks 1.1 and 3.4)
- GRETIL follows another edition and has its own conversion errors (lost ā, tva, `uJc` for ucc, `Zrc` for śc),
  so its readings were **not** adopted wholesale. Differences of orthography/sandhi (anusvāra vs nasal,
  -ss- vs -ḥs-, word-boundary sandhi) are ignored.
- A reading was changed only when the OCR form occurs nowhere in GRETIL and the GRETIL form is
  attested elsewhere (in GRETIL and/or in this text). Small inserted/omitted signs only (mātrā, virāma,
  anusvāra…); omitted syllables/words are never taken over.
- Paragraphs that do not occur in GRETIL were relabelled as Sārabodhinī; gloss paragraphs found in
  GRETIL were relabelled as Dīpikā.

Prabhāvalī (`prabhavali_KH.txt`, 1.2–3.3)
- Source: the GRETIL e-text "Bhattadipika with Prabhavali" (ed. N.S. Ananta Krishna Sastri, Bombay
  1921–22; Sansknet input; GRETIL marks it "NOT PROOF-READ"). Not collated with any printed copy.
- GRETIL mixes Dīpikā and Prabhāvalī without marking them. The Dīpikā (mūla) passages were found by
  aligning GRETIL with the OCR Dīpikā text above, removed, and replaced by `[BhD]`. Some short
  pieces of mūla may remain, and a few Prabhāvalī words next to a `[BhD]` may have been cut.
- Encoding normalized: `Z`→`z`, `Zr`+consonant→`z`, `uJc`→`ucc`, `r'X`→`rX`, `kL`→`klR`.
  Word division as in GRETIL (largely unsegmented).
- `# A.P` pāda, `## A.P.n` adhikaraṇa (as numbered in the edition; some are missing),
  `(....)` topic headings of the edition, `FN:` editor's footnote.
- Scripts: `scripts/extract.py`, `prab.py`, `pass2.py`, `prab_final.py`.
