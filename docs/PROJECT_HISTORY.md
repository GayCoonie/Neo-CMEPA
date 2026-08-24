# Project reconstruction and provenance

This repository base was reconstructed on 2026-08-24 from the project's own
artifacts rather than rewritten from scratch.

## Source precedence

1. `neo_cmepa_from_ipa2.9.ipynb` and `README_2.9.md` are the latest canonical
   implementation/specification pair found in the project files.
2. `neo_cmepa_from_ipa2.8_corrected.ipynb` and its README are retained under
   `archive/` as the immediate audited predecessor.
3. `neo_cmepa_from_source_phonemes2_3.ipynb` is retained under `archive/` as a
   distinct source-phoneme experiment. It is not silently merged into the
   canonical IPA converter because its intake assumptions differ.
4. The public repository's earlier 2.1 notebook and README establish the public
   lineage but are superseded by the 2.9 files.
5. Project conversations and LLM archives were used to recover design intent,
   corrections, rejected directions, and the development chronology. Private
   archive material is deliberately not copied into this public-facing tree.

## Recovered design constraints

- The pipeline is Middle English source work → explicit IPA/source phonemes →
  Neo-CMEPA → generative singing system.
- Neo-CMEPA is a steering orthography, not a descriptive replacement for IPA.
- Empirical sung behavior outranks elegance, symmetry, and script purity.
- Input phonemes are treated as intentional targets, not as noise to normalize
  toward a Jones-style reconstruction.
- Mixed scripts reduce competing English orthographic priors.
- Closing diphthongs terminate in contextual yod/w glides.
- Optional resyllabification and universal gemination remain disabled by
  default: later testing found them heavy-handed compared with supplying better
  IPA, even though the options remain useful for experiments.

## What changed in this reconstruction

- Promoted the notebook's converter class into an importable Python package.
- Added a command-line interface without changing 2.9 conversion behavior.
- Added regression tests for the documented mappings and optional features.
- Corrected the README's main example to match executable 2.9 output.
- Preserved prior notebooks as historical artifacts instead of deleting or
  pretending they never existed.
