# Neo-CMEPA 4.0 alpha 2

**Licensing:** Owner-controlled code is **Expat (MIT) OR Apache-2.0** (`MIT OR Apache-2.0`): choose [Expat](LICENSE) or [Apache-2.0](LICENSE-APACHE). Original non-code is [CC BY 4.0](LICENSE-CC-BY-4.0). [Scope and prior grants](LICENSING.md) and [third-party exceptions](THIRD_PARTY_NOTICES.md) apply; these files do not relicense dependencies.


**Neo-CMEPA** is a deliberately nonstandard phonetic control orthography for converting IPA into a form that generative singing systems such as **Suno** are more likely to pronounce consistently than raw IPA.

It began as a reboot of older CMEPA versions after repeated practical failures with direct IPA input. The guiding principle is **not** elegance, linguistic purity, or internal neatness. The guiding principle is:

> **If a symbol produces better sung output, it wins.**

As a result, Neo-CMEPA is:

- **phonologically informed**
- **historically aware**
- **empirically tuned**
- and often **orthographically cursed**

This branch contains the speculative IPA converter for sung trials. The current version is 4.0 alpha 2 (`4.0.0a2`). It starts from Neo-CMEPA 3.0.6. [Open the 4.0 alpha notebook in Colab](https://colab.research.google.com/github/GayCoonie/Neo-CMEPA/blob/v4.0-alpha/neo_cmepa_from_ipa.ipynb) · [Stable 3.0.6 baseline](https://github.com/GayCoonie/Neo-CMEPA/tree/56ddbbb55a760221415a5789719cb21be8ddb7ea)

---

## Core Philosophy

Neo-CMEPA is **not IPA** and is **not intended to replace IPA**.

It is a **control alphabet** designed for a specific hostile environment:

- IPA is often ignored, misread, or partially treated as gibberish by generative singing models.
- Ordinary spelling invites unwanted English-default pronunciation.
- Beautifully systematic orthographies often fail in practice.
- Mixed-script, selectively unnatural orthography can outperform both IPA and normal spelling.

Neo-CMEPA prioritizes:

1. **Pronunciation stability in TTS / music models**
2. **Reliable handling of Middle English-oriented material**
3. **Explicit syllable control**
4. **Practical approximation for messy real-world IPA**
5. **Empirical success over theoretical elegance**

---

## The 4.0 alpha 2 trial

These spellings are candidates for listening tests. The tables use lowercase output. At the start of a line the converter capitalizes the first letter by default, preserving lowercase α and ɪ. Line-initial ɛ capitalizes to Ɛ, including Ɛɛ for /ɛː/. Use `--no-capitalize-lines` to compare lowercase graphemes directly.

| Consonant | 3.0.6 | 4.0 alpha 2 |
|---|---|---|
| /ɡ/ | `g` | `ґ` |
| /ɣ/ | `γ` | `ɠ` |
| /ʃ/ | `ш` | `ş` |
| /ʒ/ | `ž` | `ժ` |
| /v/ | `v` | `վ` |
| /s/ | `σ`, `с`, `ß` | `ς` at word end, `σ` elsewhere |
| /r ɾ ɽ ʀ ʁ/ | `р` | `ρ` |
| /j/ | `y` or `й` | `ј` |

| Vowel | 3.0.6 | 4.0 alpha 2 |
|---|---|---|
| /ə/ | `ă` | `ը` |
| /œ/ | `ö` | `œu` |
| /ʊ/ | `ұ` | `ẁ` |
| /u/ | `у` | `у́` |
| /y/ | `ü` | `ӳ` |
| /aː/ | `á` | `áá` |
| /æː/ | `αι` | `әә` |
| /eː/ | `é` | `é` |
| /ɛː/ | `αι` | `ɛɛ` |
| /iː/ | `í` | `į` |
| /oː/ | `ó` | `óó` |
| /ɔː/ | `ò` | `ɔɔ` |
| /uː/ | `ú` | `ū` |

Alpha 2 restores acute `é` for /eː/ after the first alpha trial with `ȇ`. For /oː/ the trial uses the explicitly selected second-ranked candidate `óó`. The two accented u-shaped spellings for /u/ and /y/ both start with a Cyrillic letter. The first is `у́` (U+0443 U+0301), the second is `ӳ` (U+04F3). Likewise, `әә` for /æː/ uses two Cyrillic schwas (U+04D9), and `ը` for /ə/ is Armenian et (U+0568).

The alpha keeps `hw` for /ʍ/, `ɛ` for short /ɛ/, `ч` for /tʃ/, `лх` for voiceless laterals and `κν` and `гн` for historical /kn/ and /gn/ onsets. A marked or inferred falling offglide stays with its nucleus when another vowel follows. Optional glide copying can supply an onset to the following syllable.

Retained from 2.8:

- Optional universal gemination remains coda-driven: it starts from an existing coda consonant and copies that consonant forward into the next syllable or same-line word when Middle-English-style phonotactics allow it.
- The same option extends across adjacent words on the same line. When a coda consonant is actually copied into the following word, the affected words are rendered as a **single prosodically joined word** with apostrophes and no space.
- The option does **not** choose a following onset consonant and copy it backward. It also never creates onset `ll`; copied /l/ in a following onset renders as plain `l`.
- If forward cross-boundary gemination would create an awkward following onset cluster, the converter may instead double the left syllable's coda grapheme inside that same syllable. This fallback is limited to safe Latin-character spellings.
- Same-syllable duplicated `k` is written `ck`, not `kk`.

Retained from 2.7:

- **/f/ is contextual**:
  - syllable-onset /f/ -> `f`
  - syllable-coda or word-coda /f/ -> `ff`
- **Short /ɔ/ maps to literal `ɔ`**, not ordinary Latin `o`. This is intentional because literal `ɔ` works in the target systems and is used in real-world orthographies.
- **Middle-English dark-l heuristic**:
  - syllable-onset /l/ -> `l`
  - syllable-coda or word-coda /l/ -> `ll`
  - explicit IPA dark l /ɫ/ follows the same rule
  - onset /ɫ/ is still rendered as plain `l`, never `ll`, to avoid triggering Spanish-like onset-`ll` behavior in Suno's latent space.
- **Explicit /ɫ/ is mapped**, but the converter does not depend on input IPA containing /ɫ/ because AI-generated IPA often omits or misuses it.

Retained from 2.6:

- **/w/ uses two positional spellings**:
  - syllable-coda / diphthongal w-glide -> Belarusian short-u `ў`
  - onset / consonantal w -> `w`
- **Line capitalization** applies to the first alphabetic character, with the short-vowel exceptions above.
- **Optional resyllabification** can bias syllable division away from open checked-vowel syllables rather than using only the Maximum Onset Principle. Short non-schwa repair can apply across adjacent words; long-monophthong repair is word-internal only.
- **Optional diphthong-glide gemination** can copy final diphthongal `ј` / `ў` into a following vowel-starting syllable as consonantal `ј` / `w`.
- When optional short-vowel cross-word movement, glide gemination, or cross-word universal gemination happens, the affected words are rendered as a **single prosodically joined word** with apostrophes and no space.

The trills /r ʀ/, taps /ɾ ɽ/ and uvular fricative /ʁ/ use Greek rho `ρ` (U+03C1). The approximants /ɹ ɻ/ use Latin `r`, and explicitly marked [ʁ̞] keeps Cyrillic `р`. The rhotic vowels /ɚ ɝ/ use schwa plus the approximant, `ըr`. See the fallback tables below for related consonants and vowels.

---

# Alphabet

## Consonants

### Core consonants

| IPA | Neo-CMEPA 4.0 alpha |
|---|---|
| /p/ | `p` |
| /b/ | `b` |
| /t/ | `t` |
| /d/ | `d` |
| /k/ | `k` |
| /g ɡ/ | `ґ` |
| syllable-initial /kn/ cluster | `κν` |
| syllable-initial /gn/ cluster | `гн` |
| /f/ onset | `f` |
| /f/ coda | `ff` |
| /v/ | `վ` |
| /s/ | `ς` at word end, `σ` elsewhere |
| /m/ | `m` |
| /n/ | `n` |
| /l/ onset | `l` |
| /l/ coda / Middle-English dark-l heuristic | `ll` |
| /r ɾ ɽ ʀ ʁ/ | `ρ` |
| /ɹ ɻ/ | `r` |
| /w/ onset/consonantal | `w` |
| /w/ coda/offglide | `ў` |
| /j/ onset/consonantal | `ј` |
| /j/ coda/offglide | `ј` |
| /z/ | `z` |
| /h/ | `h` |

### Special consonants

| IPA | Neo-CMEPA 4.0 alpha | Notes |
|---|---|---|
| /θ/ | `θ` | chosen for output behavior, not aesthetics |
| /ð/ | `δ` | stable voiced dental |
| /ʃ/ | `ş` | voiceless sh-like fricative |
| /ʒ/ | `ժ` | voiced zh-like fricative |
| /tʃ/ | `ч` | also used for tied/untied affricate variants |
| /dʒ/ | `џ` | explicit separate representation |
| /ŋ/ | `ң` | velar nasal |
| /x/ | `kh` | voiceless velar |
| /ɣ/ | `ɠ` | voiced velar |
| /ç/ | `χ` | voiceless palatal |
| /ʍ/ | `hw` | explicit voiceless consonantal `w` |
| /ɬ/, /l̥/ (also /l̊/) | `лх` | voiceless lateral in onset or coda, Cyrillic el + kha |
| /ɫ/ onset | `l` | explicit dark l is suppressed in onset |
| /ɫ/ coda | `ll` | explicit dark l, also inferred from plain coda /l/ |

---

## The `/s/` Rule

Use Greek final sigma `ς` (U+03C2) for /s/ at the end of an output word, including a word consisting of /s/ alone. Everywhere else, including onset clusters and word-internal codas, use `σ` (U+03C3). Line-initial `σ` capitalizes to `Σ` (U+03A3).

| IPA | Output at line start | Output within a line |
|---|---|---|
| /sa/ | `Σа` | `σа` |
| /sta/ | `Σtа` | `σtа` |
| /as.ta/ | `Аσ'tа` | `аσ'tа` |
| /as/ | `Аς` | `аς` |
| /hɔrs/ | `Hɔρς` | `hɔρς` |
| /s/ | `ς` | `ς` |
| /at͡s/ | `Аtς` | `аtς` |
| /t͡sa/ | `Tσа` | `tσа` |

The choice follows the output word boundary. With default settings /as a/ gives `Аς а`. With universal gemination it becomes a single prosodic word, `Аσ'σа`, and both sigmas are internal.

---

## The F-Coda Rule

Neo-CMEPA 4.0 alpha doubles **/f/** in syllable coda and word coda position.

### Rule

- **onset /f/** -> `f`
- **syllable-coda or word-coda /f/** -> `ff`

### Examples

| IPA | Output | Reason |
|---|---|---|
| /fa/ | `Fа` at line start, otherwise `fа` | onset /f/ |
| /af/ | `Аff` at line start, otherwise `аff` | coda /f/ |
| /af.a/ | `Аff'а` at line start, otherwise `аff'а` | syllable-coda /f/ |
| /a.fa/ | `А'fа` at line start, otherwise `а'fа` | onset /f/ after a syllable boundary |

The same positional behavior is used when /ɸ/ is approximated into Neo-CMEPA /f/ territory.

---

## The Middle-English Dark-L Heuristic

Neo-CMEPA 4.0 alpha assumes Middle-English-oriented material. Because AI-generated IPA is often sloppy about dark l, the converter infers dark-l behavior from syllable position instead of waiting for explicit /ɫ/.

### Rule

- **onset /l/** -> `l`
- **coda /l/** -> `ll`
- **onset /ɫ/** -> `l`
- **coda /ɫ/** -> `ll`

### Examples

| IPA | Output | Reason |
|---|---|---|
| /la/ | `Lа` at line start, otherwise `lа` | onset /l/ stays plain |
| /al/ | `Аll` at line start, otherwise `аll` | coda /l/ uses dark-l spelling |
| /ɫa/ | `Lа` at line start, otherwise `lа` | explicit dark l is suppressed in onset |
| /aɫ/ | `Аll` at line start, otherwise `аll` | explicit dark l in coda |
| /al.a/ | `Аll'а` at line start, otherwise `аll'а` | syllable-coda dark-l heuristic |
| /a.la/ | `А'lа` at line start, otherwise `а'lа` | onset /l/ remains plain |

The converter deliberately avoids `ll` in syllable onset because that tends to pull Suno toward a Spanish-like onset sound.

---

## The Yod Rule

Every yod uses Cyrillic je `ј` (U+0458), capitalized to `Ј` (U+0408) at line start.

### Rule

An explicit /j/, a yod from palatalization, and a front offglide in a falling diphthong all use `ј`. When glide copying is enabled, both the original glide and its copy take `ј`.

### Examples

| IPA | Output | Reason |
|---|---|---|
| /ja/ | `Ја` at line start, otherwise `ја` | onset yod |
| /nja/ | `Nја` at line start, otherwise `nја` | consonantal yod before vowel |
| /aj/ | `Ај` at line start, otherwise `ај` | coda yod |
| /aɪ/ | `Ај` at line start, otherwise `ај` | repaired falling diphthong |
| /ɔɪ/ | `Ɔј` at line start, otherwise `ɔј` | repaired falling diphthong |
| /ajm/ | `Ајm` at line start, otherwise `ајm` | coda yod before final consonant |

Nonsyllabic front vowels render as `ј` in onset and coda positions.

---

## The W-Glide Rule

Neo-CMEPA uses `w` for a consonantal onset and `ў` for a diphthongal offglide.

### Rule

- **Onset /w/** -> Latin `w`
- **Coda /w/ and back offglides in falling diphthongs** -> Belarusian short-u `ў`

### Examples

| IPA | Output | Reason |
|---|---|---|
| /wa/ | `Wа` at line start, otherwise `wа` | consonantal onset /w/ |
| /aw/ | `Аў` at line start, otherwise `аў` | coda /w/ offglide |
| /aʊ/ | `Аў` at line start, otherwise `аў` | repaired falling diphthong |
| /awt/ | `Аўt` at line start, otherwise `аўt` | diphthongal /w/ before final consonant |
| /ʍa/ | `Hwа` at line start, otherwise `hwа` | voiceless consonantal /w/ cluster |

Nonsyllabic back vowels are first normalized to /w/, then rendered according to syllable position.

---

## Vowels

### Vowel nuclei

Each row shows the output for a syllabic vowel, with and without the IPA length mark. The fallback table below identifies additional inputs and their spellings. The length mark can select a distinct trial target. For example, /iː/ uses `į` while /ɪː/ keeps `í`.

| IPA | Short | Long | IPA | Short | Long |
|---|---|---|---|---|---|
| /a/ | `а` | `áá` | /e/ | `ɛ` | `é` |
| /ä/ | `α` | `á` | /ɛ/ | `ɛ` | `ɛɛ` |
| /ɑ/ | `ա` | `á` | /i/ | `ɪ` | `į` |
| /æ/ | `ә` | `әә` | /ɪ/ | `ɪ` | `í` |
| /ə/ | `ը` | `ը` | /u/ | `у́` | `ū` |
| /ø/ | `ö` | `ő` | /ʊ/ | `ẁ` | `ú` |
| /œ/ | `œu` | `ő` | /o/ | `ɔ` | `óó` |
| /y/ | `ӳ` | `ű` | /ɔ/ | `ɔ` | `ɔɔ` |
| /ʏ/ | `ü` | `ű` | /ɤ/ | `ơ` | `ơ` |
| /ɯ/ | `ư` | `ư` | | | |

---

## Diphthongs

Diphthongs are written compositionally according to the mapped vowel symbol plus the appropriate glide.

Typical examples:

| IPA | Neo-CMEPA 4.0 alpha |
|---|---|
| /aɪ/ | `ај` |
| /aʊ/ | `аў` |
| /ɔɪ/ | `ɔј` |
| /aj/ | `ај` |
| /aw/ | `аў` |

Unmarked closing diphthongs in sloppy IPA are repaired only for high offglides. An offglide belongs to the preceding vowel through syllabification. For example, /aːɪə/ gives `ááј'ը` before line capitalization. Use /a.i/ for two separate vowel nuclei. Plain intervocalic /j w/ remain eligible onsets under default syllabification, as in /ajə/ → `а'јը` and /awə/ → `а'wը`. An explicit boundary fixes the intended side in /aj.ə/ versus /a.jə/.

---

# Syllable Marking

## Suno section and performance tags

Paste section labels such as `[Verse 1]` and `[softly, with harmony]` on their own lines. The converter copies those lines exactly, including case, indentation, and punctuation. The rule applies across the whole input and works with every conversion mode.

- If at most half of the **nonblank** lines are fully enclosed in square brackets, those lines pass through unchanged.
- If more than half are bracketed, the converter reads the entire input as IPA. A single line such as `[aɪ]` therefore still converts to `Ај`.
- A label and lyrics on the same line, such as `[Verse] aɪ`, go through ordinary conversion.

## Input and output modes

The Python keywords and CLI flags below can be combined. All three options are off by default.

| Option | Effect |
|---|---|
| `strict_diphthongs=True` / `--strict-diphthongs` | Each syllabic vowel is a separate nucleus. Write an opening or closing glide with /j w/ or a supported explicitly nonsyllabic vowel such as [i̯ u̯]. |
| `no_syllabification=True` / `--no-syllabification` | Ignore syllable marks inside words, omit output apostrophes, and preserve the original word and line spacing. Sentence punctuation and compound hyphens are retained. |
| `geminate_diphthong_glides=True` / `--geminate-diphthong-glides` | A single unmarked intervocalic /j w/ gets both the coda and the onset spelling. A closing glide can also be copied before a following vowel. |

With strict input, /diuf/ and /di.uf/ both yield `dɪ'у́ff`, /djuf/ and [di̯uf] yield `dју́ff`, and /diwf/ and [diu̯f] yield `dɪўff` (lowercase examples). Without output syllable markers, strict /diuf/ gives `dɪу́ff`. Without strict input, removing the dot from /di.uf/ lets ordinary diphthong repair give `dɪўff`.

In output without syllable markers, /af al afa ala/ gives `аff аll аffа аllа`. Each `ff` or `ll` spells one coda or intervocalic phoneme. Word-initial /fa la/ gives `fа lа`. This mode skips checked-vowel resyllabification and universal consonant gemination. With glide copying enabled and line capitalization disabled, /eje ewe/ gives `ɛјјɛ ɛўwɛ`, and /aj a/ gives `ај ја` with its original space. Punctuation and line breaks block cross-word copying.

## Default syllable boundary rule

Neo-CMEPA places an apostrophe:

> **between every syllable**

This applies whether the IPA already marks syllables or not.

### Examples

| IPA | Output |
|---|---|
| /faː.dər/ | `Fáá'dըρ` at line start, otherwise `fáá'dըρ` |
| /rɔː.tə/ | `Ρɔɔ'tը` at line start, otherwise `ρɔɔ'tը` |
| /dʒeː.nə.ra.li/ | `Џé'nը'ρа'lɪ` at line start, otherwise `џé'nը'ρа'lɪ` |

The apostrophe is used for **syllable structure control**, not stress marking. Explicit IPA syllable marks are `.`, `·`, and `|`; IPA undertie `‿` is ignored as a delimiter and does not create a syllable boundary.

---

## Optional Resyllabification

By default, the converter uses a standard Maximum Onset Principle style analysis when IPA syllable marks are absent.

Neo-CMEPA 4.0 alpha provides an optional setting:

```python
RESYLLABIFY_OUTPUT = True
```

When enabled, the converter biases syllable division away from open checked-vowel syllables when possible:

- short non-schwa vowels prefer to gain a following consonant as coda when available
- long monophthongs also prefer to avoid open syllable placement when available, but **only inside the same word**
- schwa is exempt from the short-vowel pressure
- explicit IPA syllable marks are still respected
- cross-word consonant movement applies only to short non-schwa open syllables in adjacent words on the same line

When a consonant moves across a word boundary, the two words are rendered as a single prosodic word:

| IPA | Default output | With `RESYLLABIFY_OUTPUT = True` |
|---|---|---|
| /ata/ | `А'tа` | `Аt'а` |
| /a pa/ | `А pа` | `Аp'а` |
| /faːdər/ | `Fáá'dըρ` | `Fáád'ըρ` |
| /meː toː ðə/ | `Mé tóó δը` | `Mé tóó δը` |

The cross-word version removes the space only when a phoneme actually moves across the boundary. Long-vowel repair does not remove spaces across word boundaries.

---

## Optional Diphthong-Glide Gemination

Neo-CMEPA 4.0 alpha provides a separate optional setting:

```python
GEMINATE_DIPHTHONG_GLIDES = True
```

When enabled, if a syllable or word ends in a diphthongal yod or w-glide and the next syllable starts with a vowel, the converter copies a consonantal glide to the start of the next syllable:

- final diphthongal `ј` -> next onset `ј`
- final diphthongal `ў` -> next onset `w`

With syllable markers enabled, cross-word copying joins the affected words with an apostrophe. Without syllable markers, the original whitespace stays in place.

| IPA | Default output | With `GEMINATE_DIPHTHONG_GLIDES = True` |
|---|---|---|
| /eje/ | `Ɛ'јɛ` | `Ɛј'јɛ` |
| /e.je/ | `Ɛ'јɛ` | `Ɛ'јɛ` |
| /aj a/ | `Ај а` | `Ај'ја` |
| /aw a/ | `Аў а` | `Аў'wа` |
| /aɪə/, /aɪ̯ə/ | `Ај'ը` | `Ај'јը` |
| /aʊə/, /aʊ̯ə/ | `Аў'ը` | `Аў'wը` |
| /aj.a/ | `Ај'а` | `Ај'ја` |

This option can be used independently or together with resyllabification.

---

## Optional Universal Gemination

Neo-CMEPA 4.0 alpha provides a third optional setting:

```python
UNIVERSAL_GEMINATION = True
```

When enabled, the converter looks only at the **coda of the previous syllable**. If that syllable ends in a geminatable consonant, the converter tries to copy that coda consonant forward into the following syllable or same-line word.

This is intentionally not an onset-driven rule. Universal gemination does **not** take the first consonant of the next syllable and copy it backward into the previous syllable. It starts from the existing coda and goes forward from there.

This applies both inside words and across adjacent words on the same line. It never applies across line breaks, and punctuation blocks the join just as it does for the other optional cross-word repairs.

When universal gemination succeeds across a word boundary, the two words are rendered as one prosodically joined word with apostrophes and no space.

| IPA | Default output | With `UNIVERSAL_GEMINATION = True` | Reason |
|---|---|---|---|
| /ap.a/ | `Аp'а` | `Аp'pа` | coda /p/ is copied forward into a vowel-starting syllable |
| /ap.ə/ | `Аp'ը` | `Аp'pը` | bare schwa still receives the copied coda consonant |
| /al.a/ | `Аll'а` | `Аll'lа` | coda /l/ is copied forward as onset plain `l`, never onset `ll` |
| /as.pa/ | `Аσ'pа` | `Аσ'σpа` | coda /s/ can blend with following /p/ as an `sp`-type onset |
| /ap a/ | `Аp а` | `Аp'pа` | cross-word coda copying joins the words |

### Same-syllable fallback

If copying the left coda consonant forward would create an awkward onset cluster in the next syllable, the converter does **not** force a cross-boundary geminate. Instead, when the coda spelling is a safe simple Latin-character spelling, it doubles that coda grapheme inside the **left** syllable.

This fallback does not join separate words. Word-internal syllables still remain apostrophe-separated as usual.

| IPA | Default output | With `UNIVERSAL_GEMINATION = True` | Reason |
|---|---|---|---|
| /ap.ta/ | `Аp'tа` | `Аpp'tа` | /pt/ is not treated as a feasible following onset, so coda `p` doubles in the left syllable |
| /ap ta/ | `Аp tа` | `Аpp tа` | same-syllable fallback occurs, but the words remain separated |
| /ak.ta/ | `Аk'tа` | `Аck'tа` | same-syllable duplicated coda `k` uses `ck`, not `kk` |
| /ak ta/ | `Аk tа` | `Аck tа` | same-syllable fallback does not create a cross-word join |

The fallback uses an explicit inventory of coda spellings such as `pp`, `bb`, `tt`, `dd`, `ck`, `mm`, `nn` and `zz`. Coda `ff` and `ll` already encode a single consonant. Copied onset /l/ takes one `l`.

This option can be used independently or together with resyllabification and diphthong-glide gemination.

---

# Conditional syllable-initial consonant clusters

Syllable-initial /kn/ and /gn/ use `κν` and `гн`. Elsewhere /k g n/ use `k ґ n`. For example, /a.gna/ gives `а'гна` and /ag.na/ gives `аґ'nа`. A boundary in the IPA is respected.

### Examples

| IPA | Neo-CMEPA 4.0 alpha |
|---|---|
| /knixt/ | `Κνɪkht` at line start, otherwise `κνɪkht` |
| /gnat/ | `Гнаt` at line start, otherwise `гнаt` |
| /ka na/ | `Kа nа` at line start, otherwise `kа nа` |

These rules exist to preserve historically intended consonants that modern-English-biased models often suppress, without changing the ordinary mappings of /k/, /g/, and /n/.

---

# IPA Intake Rules

When the input is already in IPA, the converter treats it as the source of truth and converts it directly.

The converter will:

- strip IPA framing such as `/.../` and `[...]`
- treat IPA undertie `‿` as an ignored delimiter, not as a syllable marker
- ignore primary and secondary stress marks
- preserve whitespace, line breaks, and stanza breaks
- preserve punctuation
- capitalize the first word of every output line
- respect explicit IPA syllable marks where present
- infer syllable boundaries when absent
- optionally resyllabify inferred syllables using checked-vowel-biased behavior
- optionally geminate final diphthongal yod/w glides into following vowel-starting syllables
- optionally apply universal consonant gemination across syllable boundaries and same-line word boundaries
- convert tied and untied affricates equivalently
- repair unmarked high closing diphthongs such as /aɪ/ and /aʊ/
- approximate unsupported IPA symbols to the nearest useful Neo-CMEPA value where possible
- report warnings for approximations or unhandled symbols

---

# Affricates

These are explicitly recognized in both tied and untied forms.

| IPA input | Neo-CMEPA 4.0 alpha |
|---|---|
| `tʃ`, `t͡ʃ`, `t͜ʃ`, `ʧ` | `ч` |
| `dʒ`, `d͡ʒ`, `d͜ʒ`, `ʤ` | `џ` |
| `t͡s`, `t͜s`, `ʦ` | `tς` at word end, `tσ` elsewhere |
| `d͡z`, `d͜z`, `ʣ` | `dz` |

---

# Approximation Policy

Neo-CMEPA 4.0 alpha is intentionally forgiving.

If the IPA contains symbols that are not directly represented in the core Neo-CMEPA inventory, the converter approximates them to the nearest supported value whenever possible.

## Audited fallback bins

### Rhotic bin

| IPA | Approximation |
|---|---|
| /ɹ ɻ/ | Latin `r` |
| /r ɾ ɽ ʀ ʁ/ | Greek `ρ` |
| /ʁ̞/ | Cyrillic `р` fallback |

The lowering mark on [ʁ̞] distinguishes the uvular approximant from the fricative [ʁ].

### Sibilant / postalveolar bin

| IPA | Approximation |
|---|---|
| /ʃ/ | `ş` |
| /ʒ/ | `ժ` |
| /ʂ ɕ/ | `ş` |
| /ʐ ʑ/ | `ժ` |

The voiced and voiceless sh-like series are not collapsed together.

### Vowel fallback bins

| IPA | Approximation |
|---|---|
| /ɐ/ | short `ă`, long `á` |
| /ɶ/ | short `œu`, long `ő` |
| /ɒ/ | short `ɔ`, long `ò` |
| /ɘ ɜ ɞ/ | `ը` |
| /ɨ/ | short `ɪ`, long `í`, nonsyllabic forms become yod |
| /ʉ/ | short `ẁ`, long `ú`, nonsyllabic forms become a w-glide |
| /ɵ/ | short `ɔ`, long `ó` |
| /ʌ ʌː/ | `ă` |

Precomposed `ä` and decomposed `ä` both select Greek `α`. As a practical quantization, retracted `a̠`, advanced `ɑ̟`, and centralized `ɑ̈` also select that central bin. Other fine phonetic detail can still be approximated. For example, `æ̝` stays in the ash bin, and `ɤ̟` keeps `ơ`. The vowel spelling changes only when the segment is a nucleus. In `/aʊ̯/` the marked offglide is still `ў`.

### Other common consonant approximations

| IPA | Approximation |
|---|---|
| /ɡ/ | same output as /g/, `ґ` |
| /c q ɢ ɟ/ | approximated to `k` or `ґ` |
| /ʈ ɖ/ | approximated to `t` / `d` |
| /ɲ ɳ/ | approximated to `n` |
| /ɮ/ | approximated to `z` |
| /ɫ/ | contextually mapped as dark-l territory: onset `l`, coda `ll` |
| /ʎ ʟ ɭ/ | approximated to contextual /l/ territory |
| /β/ | mapped to Neo-CMEPA voiced fricative `β` |
| /ɸ/ | approximated to contextual /f/ territory: onset `f`, coda `ff` |
| /ʋ ɰ/ | approximated to `w`, then rendered contextually as `w` or `ў` |
| /ʝ/ | approximated as consonantal yod `ј` |
| /ɥ/ | approximated as yod + `w` |
| /ɦ/ | approximated to `h` |
| /ʔ/ | approximated to `h` |
| /χ ħ ʜ ɧ/ | approximated toward `kh` |
| syllabic consonants | rendered with `ը` before the consonant |
| nonsyllabic front vowels | approximated to yod `ј` |
| nonsyllabic back vowels | approximated to `w`, then rendered as `ў` or `w` by position |

If a symbol still cannot be handled, it is marked explicitly rather than silently deleted.

---

# Why Neo-CMEPA Looks Like This

Because raw IPA often fails in the target environment.

Neo-CMEPA is the product of repeated practical discoveries such as:

- the “correct” symbol often performs worse than the ugly one
- certain scripts are overinterpreted by the model
- some symbols become whole syllables instead of consonants
- some letters carry unwanted language priors
- positional variants can outperform one-symbol-fits-all mapping

So Neo-CMEPA should be understood as:

> **a hostile-environment phonetic control orthography**

not as a normal phonetic alphabet.

---

# Design Notes

## Why mixed scripts?

Because mixed scripts often reduce English-default guessing and force the model into more controlled segmental behavior.

## Why not just use IPA?

Because in practice, models such as Suno often read IPA inconsistently or partially ignore it.

## Why not make the system fully elegant and systematic?

Because elegance is not the main goal.

The main goal is:

- **stable sung pronunciation**
- **predictable phonetic steering**
- **usable output on real model behavior**

If a bizarre grapheme performs better, it is preferred.

---

# Example

## Input IPA

```text
/swɛt sɔŋ fal al knixt gnat ʍeːl wɔːrd rɛːd rɔːtə faːdər θaŋk ja aɪ aʊ ʒa/
```

## Example Neo-CMEPA 4.0 alpha output

```text
Σwɛt σɔң fаll аll κνɪkht гнаt hwéll wɔɔρd ρɛɛd ρɔɔ'tը fáá'dըρ θаңk ја ај аў ժа
```

This example is regression-tested against the alpha converter with all optional
structural repairs disabled.

---

# Usage

## Python package and command line

The converter now has an importable package and a small command-line interface.
It has no runtime dependencies beyond Python 3.9 or newer.

```bash
python -m pip install "git+https://github.com/GayCoonie/Neo-CMEPA.git@v4.0-alpha"
printf '/swɛt sɔŋ/' | neo-cmepa
```

Or from Python:

```python
from neo_cmepa import NeoCMEPAConverter

converter = NeoCMEPAConverter()
text, notes = converter.convert_text('/swɛt sɔŋ/')
```

From a local checkout of `v4.0-alpha`, install with `python -m pip install -e .`. Run the regression suite with

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

## Colab notebook

Open the alpha notebook, paste IPA into the input cell and run all cells. [Launch in Colab](https://colab.research.google.com/github/GayCoonie/Neo-CMEPA/blob/v4.0-alpha/neo_cmepa_from_ipa.ipynb)

The notebook will:

1. convert the input into Neo-CMEPA 4.0 alpha
2. capitalize the first word of every output line
3. print the result
4. save the result to `neo_cmepa_output.txt`
5. print warnings for approximations or unsupported IPA

## Notebook options

```python
RESYLLABIFY_OUTPUT = False
GEMINATE_DIPHTHONG_GLIDES = False
UNIVERSAL_GEMINATION = False
STRICT_DIPHTHONGS = False
NO_SYLLABIFICATION = False
CAPITALIZE_LINES = True
```

- Set `RESYLLABIFY_OUTPUT = True` to enable checked-vowel-biased resyllabification, including across adjacent words in the same line.
- Set `GEMINATE_DIPHTHONG_GLIDES = True` to copy final diphthongal yod/w glides before vowel-starting syllables.
- Set `UNIVERSAL_GEMINATION = True` to copy existing coda consonants forward across syllable boundaries and same-line word boundaries where feasible, with same-syllable Latin coda doubling as a fallback.
- Leave `CAPITALIZE_LINES = True` for line capitalization.

---

# Scope

Neo-CMEPA 4.0 alpha is primarily tuned for:

- Middle English-oriented pronunciation work
- lyric preparation for TTS / singing models
- IPA cleanup into a more behaviorally reliable orthography

It may also be useful more broadly, but it is **not** intended as a universal phonetic standard.

---

# Final Principle

Neo-CMEPA is built on one practical belief:

> **A symbol is good if the model sings it correctly.**

Everything else is secondary.

---

# Repository layout

- `src/neo_cmepa/` — 4.0 alpha converter and CLI
- `tests/` — executable behavior contract
- `neo_cmepa_from_ipa.ipynb` — current standalone Colab workflow at the
  repository root for compatibility with the original public release
- `notebooks/` — mirrored current notebook for the structured project layout
- `archive/` — immediate predecessors and the separate source-phoneme branch
- `docs/PROJECT_HISTORY.md` — reconstruction and provenance
- `docs/ROADMAP.md` — unresolved empirical and engineering work
- `CHANGELOG.md` — recovered version lineage
