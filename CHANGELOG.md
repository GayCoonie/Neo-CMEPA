# Changelog

## 4.0 alpha 5

Package version `4.0.0a5`. These controls are selected for audition against the 3.5 singing baseline.

- Use `ҷ` for /dʒ/ and `ц` for /ts/, including tie-bar forms and IPA ligatures. A syllable boundary can distinguish /at.sa/ from /at͡sa/ in ordinary syllabification.
- Write short /e i o ʊ/ with `é í ο ụ`. The third letter is Greek omicron. Long /eː iː oː/ keep `ė į óó`. Short /ʉ/ retains `ẁ`. The existing fallback for /ɪː ɨː/ shares `í` with short /i/.
- Write /ɯː/ as `u’` (U+0075, U+2019) and /ɯ/ as `ư`. The final curly mark survives both lowercase and capitalized output, including when syllable separators are omitted.

## 4.0 alpha 4

Package version `4.0.0a4`.

The Hob and Lowrie singing trial restored Latin `g v z` for /ɡ v z/ and doubled `óó` for /oː/. Velar /x/ takes `kh` and palatal /ç/ takes Greek `χ`.

- Use Latin `y` for onset /j/ and Cyrillic short i `й` for a coda or falling offglide. A coda copied before a vowel supplies onset `y`, as in /wɪj ɑː/ → `Wịй'yá` with glide copying enabled. Syllabic /ɪ ɪ̈/ keeps `ị`.
- Capitalize the first alphabetic character of a converted line using Unicode uppercase. Greek alpha becomes `Α`, and an isolated /s/ becomes `Σ` at line start. Lowercase word-final /s/ still uses `ς`.
- Restore `dz` for /d͡z/, `z` for the /ɮ/ approximation, and `gg` and `zz` in the optional same-syllable coda-doubling fallback.

## 4.0 alpha 3

Package version `4.0.0a3`.

- Use `č` for /tʃ/ and Greek `χ` for both /ç/ and /x/. The /χ ħ ʜ ɧ/ approximations also use `χ`.
- Use Armenian `զ` for /z/ and the /ɮ/ approximation, and `dզ` for /d͡z/. The optional Latin coda-doubling fallback now leaves `զ` single.
- Use Latin `ị` for syllabic KIT /ɪ ɪ̈/ and its short /i ɨ/ approximations. Line-initial `ị` capitalizes to `Ị`. A front offglide continues to use Cyrillic je `ј`.
- Restore Romanian `ă` for schwa, merging its spelling with STRUT. Rhotic /ɚ ɝ/ give `ăr`, and syllabic consonants take `ă` before the consonant.
- Use Greek lowercase `α` for short /a/ as well as /ä/. Use `ả`, `ė` and `ũũ` for /aː eː oː/ respectively. Short /u/ uses Latin `ú`, long /uː/ keeps `ū`, and short /y/ uses Cyrillic straight u `ү`.

## 4.0 alpha 2

Package version `4.0.0a2`.

- Use Cyrillic je `ј` for /j/ in every position, including yod from palatalization, diphthong offglides and their optional onset copies. Line-initial /j/ capitalizes to `Ј`.
- Use Greek rho `ρ` for /r ɾ ɽ ʀ ʁ/. The approximants /ɹ ɻ/ keep Latin `r`, including in `ըr` for /ɚ ɝ/. The explicitly marked uvular approximant [ʁ̞] keeps Cyrillic `р`.
- Restore acute `é` for /eː/. Apply normal line capitalization to open e, giving `Ɛ` for short /ɛ/ and `Ɛɛ` for long /ɛː/.

## 4.0 alpha 1

Experimental branch `v4.0-alpha` descends from 3.0.6. Package version `4.0.0a1`.

- Use `ґ ɠ ş ժ վ` for /ɡ ɣ ʃ ʒ v/. Spell word-final /s/ with Greek `ς`, including isolated /s/. Elsewhere use `σ`, capitalized to `Σ` at line start. In a prosodic join, an internal /s/ uses `σ`. The /t͡s/ affricate uses `tς` finally and `tσ` elsewhere.
- Give the trill /r/ and taps /ɾ ɽ/ Armenian reh `ր`. The approximants /ɹ ɻ/ use Latin `r`, and uvular /ʀ ʁ/ use Cyrillic `р`.
- Use `áá ȇ į óó ū әә ɔɔ ɛɛ` for /aː eː iː oː uː æː ɔː ɛː/ respectively.
- Use `у́ ӳ œu ը ẁ` for short /u y œ ə ʊ/ respectively. Syllabic /u/ takes Cyrillic у with combining acute, while /y/ takes Cyrillic ӳ with double acute.

## 3.0.6

- Use Cyrillic а for short /a/, Greek α for /ä/, Latin ɪ for the KIT bin and Latin ɛ for the DRESS bin. Short /ɐ/ joins /ʌ ə/ at ă. Explicit long vowels retain their previous outputs.
- Spell /v/ with Latin v and /ɹ ɻ/ with Latin r. Rhotic trills and taps retain Cyrillic р. IPA /β/ retains Greek β.
- Apply the positional w-glide rule to /ɰ/, including ў after a nucleus. Preserve short α, ɪ and ɛ in line-initial position.

## 3.0.5

- Distinguish short /æ a ä ɑ/ as ә, Latin a, Cyrillic а, and Armenian ա. Quantize /ɐ/ to central Cyrillic а. Normalize open-vowel position marks before dropping other phonetic detail.
- Separate short /ʊ/ (ұ) from cardinal /u/ (у). Continue using the existing explicitly long vowel spellings.
- Recognize /ɘ/ and /ɶ/ as vowel nuclei with schwa and front-rounded fallbacks.

## 3.0.4

- Spell syllabic /ɤ/ with ơ and /ɯ/ with ư. Both use the same letter for long and short input.
- Map STRUT /ʌ/ to the existing schwa spelling ă.

## 3.0.3

- Change the long open /aː/ bin from Greek α to Latin á.
- Use Cyrillic лх for /ɬ/ and voiceless laterals, including ring-marked /l̥/ and /l̊/. Remove the former /s/ approximation and its ß gemination fallback.

## 3.0.2

- Pass fully square-bracketed lyric lines through verbatim unless a strict majority of nonblank lines is bracketed, in which case the whole input uses ordinary IPA conversion.

## 3.0.1

- Recognize intervocalic /j w/ before onset assignment when glide copying is enabled.
- Add strict diphthong input and output without syllable markers to the package, CLI and notebook.
- Preserve word spacing and single-phoneme ff/ll spellings in the new output mode.

## 3.0 — 2026-12-07

- Add short/long front rounded bins ö/ő and ü/ű, Latin a for short ash and αι for long ash.
- Give /ɣ/ and /ç/ dedicated Greek glyphs γ and χ. Use Cyrillic гн for syllable-initial /gn/.
- Keep recognized closing offglides with their nucleus before another vowel, including within partially marked words. Optional gemination copies the glide into a following onset.
- Apply the selected structural options within each dash-separated component.

## 2.9 — 2026-06-15

- Treat IPA undertie `‿` as an ignored delimiter.
- Render syllable-initial historical `/kn/` as conditional `κν`.
- Retain `g'n` for historical initial `/gn/`.

## 2.8 — 2026-06-14

- Add optional coda-driven universal gemination.
- Add same-syllable fallback reinforcement when forward copying is blocked.
- Preserve coda-only directionality and avoid onset `ll`.

## 2.7 — 2026-06-14

- Map `/v/` to Greek `β`.
- Make `/f/` and `/l/` context-sensitive in onset versus coda.
- Map short `/ɔ/` to literal `ɔ`.

## 2.6 — 2026-06-14

- Split consonantal and diphthongal `w`/yod forms.
- Restore Latin `y` for consonantal yod.
- Add line capitalization and optional resyllabification/glide gemination.

## 2.5 — 2026-06-13

- Audit approximation bins.
- Map rhotics to Cyrillic `р` and split `/ʃ/` from `/ʒ/`.

## 2.2–2.4 — 2026-06-11 to 2026-06-12

- Repair closing diphthongs and broaden IPA intake.
- Versions 2.3 and 2.4 were exploratory branches; 2.5 was audited against 2.2.

## 2.1 — 2026-03-25

- First public GitHub release.
