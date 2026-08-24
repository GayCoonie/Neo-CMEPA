# Roadmap and open research questions

## Stabilize the 2.9 baseline

- Expand regression coverage with validated song-level IPA/CMEPA pairs.
- Record empirical Suno results separately from purely phonological tests.
- Decide which optional structural repairs deserve long-term support.
- Keep notebook and package behavior synchronized through generated checks.

## Mapping profiles

The archives repeatedly identify the need to select coherent mapping sets
rather than continuously enlarging one universal table. A future version can
separate:

- the canonical Middle English profile;
- carefully scoped modern-English/source-phoneme intake;
- other Germanic or historical-language profiles;
- experimental cross-language mappings.

This should not weaken the Middle English defaults merely to increase nominal
IPA coverage.

## Unresolved mappings

- A reliable distinct `/æ/` steering grapheme remains unresolved for broader
  modern/cross-language use. The 2.9 Middle English profile currently bins it
  with short open `/a/`.
- `gn` remains `g'n` pending the same kind of empirical testing that led to
  conditional `κν` for `kn`.
- The same-syllable universal-gemination allowlist needs corpus-backed tests,
  especially around mixed-script codas and `/ŋg/`.

## Distribution

- Choose an explicit open-source license before a tagged public release.
- Add CI after the baseline test corpus is accepted.
- Tag the reconstructed baseline only after repository review.
