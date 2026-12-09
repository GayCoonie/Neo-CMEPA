# Neo-CMEPA 3.0.5

**Licensing:** Owner-controlled code is **Expat (MIT) OR Apache-2.0** (`MIT OR Apache-2.0`): choose [Expat](LICENSE) or [Apache-2.0](LICENSE-APACHE). Original non-code is [CC BY 4.0](LICENSE-CC-BY-4.0). [Scope and prior grants](LICENSING.md) and [third-party exceptions](THIRD_PARTY_NOTICES.md) apply; these files do not relicense dependencies.


**Neo-CMEPA** is a deliberately nonstandard phonetic control orthography for converting IPA into a form that generative singing systems such as **Suno** are more likely to pronounce consistently than raw IPA.

It began as a reboot of older CMEPA versions after repeated practical failures with direct IPA input. The guiding principle is **not** elegance, linguistic purity, or internal neatness. The guiding principle is:

> **If a symbol produces better sung output, it wins.**

As a result, Neo-CMEPA is:

- **phonologically informed**
- **historically aware**
- **empirically tuned**
- and often **orthographically cursed**

This repository contains a converter from IPA to **Neo-CMEPA 3.0**.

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

## Version

Neo-CMEPA 3.0 builds on the 2.9 IPA converter. The tables below give lowercase mappings. The first letter of each output line is capitalized by default.

- Short /ø œ/ and /y ʏ/ use `ö` and `ü`. Their long counterparts use `ő` and `ű`.
- Short /æ a ä ɑ/ use `ә a а ա` respectively. Short /ʊ/ uses `ұ`, and cardinal /u/ uses `у`. Explicit length retains the earlier long spellings.
- Long /aː/ uses Latin `á` (U+00E1). In sung trials the former Greek alpha spelling tended to clip the vowel.
- Voiceless laterals share `лх`, including /ɬ/, ring-marked /l̥ ɫ̥ ɭ̊ ʎ̥ ʟ̥/, and belted variants such as /ꞎ/.
- /ɣ/ uses Greek gamma `γ`, /ç/ uses Greek chi `χ`, and /x/ keeps `kh`.
- Syllable-initial /gn/ uses Cyrillic `гн`, alongside Greek `κν` for /kn/.
- A marked or inferred falling offglide stays with its nucleus when another vowel follows. Optional glide copying still supplies an onset to the following syllable.

Retained from 2.8:

- Optional universal gemination remains coda-driven: it starts from an existing coda consonant and copies that consonant forward into the next syllable or same-line word when Middle-English-style phonotactics allow it.
- The same option extends across adjacent words on the same line. When a coda consonant is actually copied into the following word, the affected words are rendered as a **single prosodically joined word** with apostrophes and no space.
- The option does **not** choose a following onset consonant and copy it backward. It also never creates onset `ll`; copied /l/ in a following onset renders as plain `l`.
- If forward cross-boundary gemination would create an awkward following onset cluster, the converter may instead double the left syllable's coda grapheme inside that same syllable. This fallback is limited to safe Latin-character spellings.
- Same-syllable duplicated `k` is written `ck`, not `kk`.

Retained from 2.7:

- **/v/ maps to Greek beta `β`**, replacing Latin `v` as the Neo-CMEPA voiced fricative symbol.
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

- **Consonantal yod is Latin `y`**, not Serbian Cyrillic `ј`.
- **Yod remains split contextually**:
  - syllable-coda / diphthongal yod -> `й`
  - onset / consonantal yod -> `y`
- **/w/ is split the same way as yod**:
  - syllable-coda / diphthongal w-glide -> Belarusian short-u `ў`
  - onset / consonantal w -> `w`
- **Output capitalizes the first word of every line** by capitalizing the first alphabetic character on each output line.
- **Optional resyllabification** can bias syllable division away from open checked-vowel syllables rather than using only the Maximum Onset Principle. Short non-schwa repair can apply across adjacent words; long-monophthong repair is word-internal only.
- **Optional diphthong-glide gemination** can copy final diphthongal `й` / `ў` into a following vowel-starting syllable as consonantal `y` / `w`.
- When optional short-vowel cross-word movement, glide gemination, or cross-word universal gemination happens, the affected words are rendered as a **single prosodically joined word** with apostrophes and no space.

Retained from the 2.5 audit:

- **/r/ maps to Cyrillic `р`**, not Greek `ρ`.
- **/ʃ/ and /ʒ/ are split**:
  - /ʃ/ -> `ш`
  - /ʒ/ -> `ž`
- Fallback binning remains audited so broad IPA approximations are more logically grouped:
  - /ɒ/ stays in the /ɔ/ bin rather than the /a/ bin
  - /ʉ/ falls on the /u/ and w side rather than the /i/ and yod side
  - /ɐ/ falls to the central open bin
  - /ɜ/ and /ɞ/ reduce to schwa `ă`
  - rhotic approximations use Cyrillic `р`

---

# Alphabet

## Consonants

### Core consonants

| IPA | Neo-CMEPA 3.0 |
|---|---|
| /p/ | `p` |
| /b/ | `b` |
| /t/ | `t` |
| /d/ | `d` |
| /k/ | `k` |
| /g/ | `g` |
| syllable-initial /kn/ cluster | `κν` |
| syllable-initial /gn/ cluster | `гн` |
| /f/ onset | `f` |
| /f/ coda | `ff` |
| /v/ | `β` |
| /m/ | `m` |
| /n/ | `n` |
| /l/ onset | `l` |
| /l/ coda / Middle-English dark-l heuristic | `ll` |
| /r/ | `р` |
| /w/ onset/consonantal | `w` |
| /w/ coda/offglide | `ў` |
| /j/ onset/consonantal | `y` |
| /j/ coda/offglide | `й` |
| /z/ | `z` |
| /h/ | `h` |

### Special consonants

| IPA | Neo-CMEPA 3.0 | Notes |
|---|---|---|
| /θ/ | `θ` | chosen for output behavior, not aesthetics |
| /ð/ | `δ` | stable voiced dental |
| /ʃ/ | `ш` | voiceless sh-like fricative |
| /ʒ/ | `ž` | voiced zh-like fricative |
| /tʃ/ | `ч` | also used for tied/untied affricate variants |
| /dʒ/ | `џ` | explicit separate representation |
| /ŋ/ | `ң` | velar nasal |
| /x/ | `kh` | voiceless velar |
| /ɣ/ | `γ` | voiced velar |
| /ç/ | `χ` | voiceless palatal |
| /ʍ/ | `hw` | explicit voiceless consonantal `w` |
| /ɬ/, /l̥/ (also /l̊/) | `лх` | voiceless lateral in onset or coda, Cyrillic el + kha |
| /ɫ/ onset | `l` | explicit dark l is suppressed in onset |
| /ɫ/ coda | `ll` | explicit dark l, also inferred from plain coda /l/ |

---

## The `/s/` Rule

Neo-CMEPA uses **contextual allography** for **/s/**.

This is intentional.

### Rule

- **syllable-initial /s/ before a vowel** -> `σ`
- **syllable-initial /s/ before a consonant** -> `с`
- **all other /s/** -> `ß`

### Examples

| IPA | Output | Reason |
|---|---|---|
| /sa/ | `Σa` at line start, otherwise `σa` | syllable-initial before vowel |
| /sta/ | `Сta` at line start, otherwise `сta` | syllable-initial before consonant |
| /as/ | `Aß` at line start, otherwise `aß` | final / coda /s/ |
| /hɔrs/ | `Hɔрß` at line start, otherwise `hɔрß` | final /s/ |

The capitalization shown at line start is a 3.0 output-formatting rule. The underlying /s/ mapping is unchanged.

---

## The F-Coda Rule

Neo-CMEPA 3.0 doubles **/f/** in syllable coda and word coda position.

### Rule

- **onset /f/** -> `f`
- **syllable-coda or word-coda /f/** -> `ff`

### Examples

| IPA | Output | Reason |
|---|---|---|
| /fa/ | `Fa` at line start, otherwise `fa` | onset /f/ |
| /af/ | `Aff` at line start, otherwise `aff` | coda /f/ |
| /af.a/ | `Aff'a` at line start, otherwise `aff'a` | syllable-coda /f/ |
| /a.fa/ | `A'fa` at line start, otherwise `a'fa` | onset /f/ after a syllable boundary |

The same positional behavior is used when /ɸ/ is approximated into Neo-CMEPA /f/ territory.

---

## The Middle-English Dark-L Heuristic

Neo-CMEPA 3.0 assumes Middle-English-oriented material. Because AI-generated IPA is often sloppy about dark l, the converter infers dark-l behavior from syllable position instead of waiting for explicit /ɫ/.

### Rule

- **onset /l/** -> `l`
- **coda /l/** -> `ll`
- **onset /ɫ/** -> `l`
- **coda /ɫ/** -> `ll`

### Examples

| IPA | Output | Reason |
|---|---|---|
| /la/ | `La` at line start, otherwise `la` | onset /l/ stays plain |
| /al/ | `All` at line start, otherwise `all` | coda /l/ uses dark-l spelling |
| /ɫa/ | `La` at line start, otherwise `la` | explicit dark l is suppressed in onset |
| /aɫ/ | `All` at line start, otherwise `all` | explicit dark l in coda |
| /al.a/ | `All'a` at line start, otherwise `all'a` | syllable-coda dark-l heuristic |
| /a.la/ | `A'la` at line start, otherwise `a'la` | onset /l/ remains plain |

The converter deliberately avoids `ll` in syllable onset because that tends to pull Suno toward a Spanish-like onset sound.

---

## The Yod Rule

Neo-CMEPA 3.0 splits yod into two output symbols.

### Rule

- **Onset /j/** -> Latin `y`
- **Palatalization-derived yod before a vowel** -> Latin `y`
- **Coda /j/ and front offglides in falling diphthongs** -> Cyrillic short-i `й`

### Examples

| IPA | Output | Reason |
|---|---|---|
| /ja/ | `Ya` at line start, otherwise `ya` | onset yod |
| /nja/ | `Nya` at line start, otherwise `nya` | consonantal yod before vowel |
| /aj/ | `Aй` at line start, otherwise `aй` | coda yod |
| /aɪ/ | `Aй` at line start, otherwise `aй` | repaired falling diphthong |
| /ɔɪ/ | `Ɔй` at line start, otherwise `ɔй` | repaired falling diphthong |
| /ajm/ | `Aйm` at line start, otherwise `aйm` | coda yod before final consonant |

Nonsyllabic front vowels are first normalized to yod, then rendered according to syllable position.

---

## The W-Glide Rule

Neo-CMEPA 3.0 treats /w/ like yod: consonantal onset /w/ and diphthongal /w/ offglide are deliberately separated.

### Rule

- **Onset /w/** -> Latin `w`
- **Coda /w/ and back offglides in falling diphthongs** -> Belarusian short-u `ў`

### Examples

| IPA | Output | Reason |
|---|---|---|
| /wa/ | `Wa` at line start, otherwise `wa` | consonantal onset /w/ |
| /aw/ | `Aў` at line start, otherwise `aў` | coda /w/ offglide |
| /aʊ/ | `Aў` at line start, otherwise `aў` | repaired falling diphthong |
| /awt/ | `Aўt` at line start, otherwise `aўt` | diphthongal /w/ before final consonant |
| /ʍa/ | `Hwa` at line start, otherwise `hwa` | voiceless consonantal /w/ cluster |

Nonsyllabic back vowels are first normalized to /w/, then rendered according to syllable position.

---

## Vowels

### Short vowels

| IPA | Neo-CMEPA 3.0 |
|---|---|
| /æ/ | `ә` (Cyrillic schwa, U+04D9) |
| /a/ | `a` (Latin a, U+0061) |
| /ä/ | `а` (Cyrillic a, U+0430) |
| /ɑ/ | `ա` (Armenian ayb, U+0561) |
| /ø œ/ | `ö` |
| /y ʏ/ | `ü` |
| /ɛ/ | `э` |
| /ɪ/ | `і` |
| /ɔ/ | `ɔ` |
| /ʊ/ | `ұ` |
| /u/ | `у` |
| /ə ʌ/ | `ă` |
| /ɤ ɤː/ | `ơ` |
| /ɯ ɯː/ | `ư` |

### Long open vowels

| IPA | Neo-CMEPA 3.0 |
|---|---|
| /aː äː ɑː ɐː/ | `á` |
| /ɛː æː/ | `αι` |
| /ɔː/ | `ò` |

### Long close and front rounded vowels

| IPA | Neo-CMEPA 3.0 |
|---|---|
| /eː/ | `é` |
| /iː/ | `í` |
| /øː œː/ | `ő` |
| /yː ʏː/ | `ű` |
| /oː/ | `ó` |
| /uː ʊː ʉː/ | `ú` |

---

## Diphthongs

Diphthongs are written compositionally according to the mapped vowel symbol plus the appropriate glide.

Typical examples:

| IPA | Neo-CMEPA 3.0 |
|---|---|
| /aɪ/ | `aй` |
| /aʊ/ | `aў` |
| /ɔɪ/ | `ɔй` |
| /aj/ | `aй` |
| /aw/ | `aў` |

Unmarked closing diphthongs in sloppy IPA are repaired only for high offglides. An offglide belongs to the preceding vowel through syllabification. For example, /aːɪə/ gives `áй'ă` before line capitalization. Use /a.i/ for two separate vowel nuclei. Plain intervocalic /j w/ remain eligible onsets under default syllabification, as in /ajə/ → `a'yă` and /awə/ → `a'wă`. An explicit boundary fixes the intended side in /aj.ə/ versus /a.jə/.

---

# Syllable Marking

## Suno section and performance tags

Paste section labels such as `[Verse 1]` and `[softly, with harmony]` on their own lines. The converter copies those lines exactly, including case, indentation, and punctuation. The rule applies across the whole input and works with every conversion mode.

- If at most half of the **nonblank** lines are fully enclosed in square brackets, those lines pass through unchanged.
- If more than half are bracketed, the converter reads the entire input as IPA. A single line such as `[aɪ]` therefore still converts to `Aй`.
- A label and lyrics on the same line, such as `[Verse] aɪ`, go through ordinary conversion.

## Input and output modes

The Python keywords and CLI flags below can be combined. All three options are off by default.

| Option | Effect |
|---|---|
| `strict_diphthongs=True` / `--strict-diphthongs` | Each syllabic vowel is a separate nucleus. Write an opening or closing glide with /j w/ or a supported explicitly nonsyllabic vowel such as [i̯ u̯]. |
| `no_syllabification=True` / `--no-syllabification` | Ignore syllable marks inside words, omit output apostrophes, and preserve the original word and line spacing. Sentence punctuation and compound hyphens are retained. |
| `geminate_diphthong_glides=True` / `--geminate-diphthong-glides` | A single unmarked intervocalic /j w/ gets both the coda and the onset spelling. A closing glide can also be copied before a following vowel. |

With strict input, /diuf/ and /di.uf/ both yield `dі'уff`, /djuf/ and [di̯uf] yield `dyуff`, and /diwf/ and [diu̯f] yield `dіўff` (lowercase examples). Without output syllable markers, strict /diuf/ gives `dіуff`. Without strict input, removing the dot from /di.uf/ lets ordinary diphthong repair give `dіўff`.

In output without syllable markers, /af al afa ala/ gives `aff all affa alla`. Each `ff` or `ll` spells one coda or intervocalic phoneme. Word-initial /fa la/ gives `fa la`. This mode skips checked-vowel resyllabification and universal consonant gemination. With glide copying enabled, /eje ewe/ gives `эйyэ эўwэ`, and /aj a/ gives `aй ya` with its original space. Punctuation and line breaks block cross-word copying.

## Default syllable boundary rule

Neo-CMEPA places an apostrophe:

> **between every syllable**

This applies whether the IPA already marks syllables or not.

### Examples

| IPA | Output |
|---|---|
| /faː.dər/ | `Fá'dăр` at line start, otherwise `fá'dăр` |
| /rɔː.tə/ | `Рò'tă` at line start, otherwise `рò'tă` |
| /dʒeː.nə.ra.li/ | `Џé'nă'рa'li` at line start, otherwise `џé'nă'рa'li` |

The apostrophe is used for **syllable structure control**, not stress marking. Explicit IPA syllable marks are `.`, `·`, and `|`; IPA undertie `‿` is ignored as a delimiter and does not create a syllable boundary.

---

## Optional Resyllabification

By default, the converter uses a standard Maximum Onset Principle style analysis when IPA syllable marks are absent.

Neo-CMEPA 3.0 provides an optional setting:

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
| /ata/ | `A'ta` | `At'a` |
| /a pa/ | `A pa` | `Ap'a` |
| /faːdər/ | `Fá'dăр` | `Fád'ăр` |
| /meː toː ðə/ | `Mé tó δă` | `Mé tó δă` |

The cross-word version removes the space only when a phoneme actually moves across the boundary. Long-vowel repair does not remove spaces across word boundaries.

---

## Optional Diphthong-Glide Gemination

Neo-CMEPA 3.0 provides a separate optional setting:

```python
GEMINATE_DIPHTHONG_GLIDES = True
```

When enabled, if a syllable or word ends in a diphthongal yod or w-glide and the next syllable starts with a vowel, the converter copies a consonantal glide to the start of the next syllable:

- final diphthongal `й` -> next onset `y`
- final diphthongal `ў` -> next onset `w`

With syllable markers enabled, cross-word copying joins the affected words with an apostrophe. Without syllable markers, the original whitespace stays in place.

| IPA | Default output | With `GEMINATE_DIPHTHONG_GLIDES = True` |
|---|---|---|
| /eje/ | `Э'yэ` | `Эй'yэ` |
| /e.je/ | `Э'yэ` | `Э'yэ` |
| /aj a/ | `Aй a` | `Aй'ya` |
| /aw a/ | `Aў a` | `Aў'wa` |
| /aɪə/, /aɪ̯ə/ | `Aй'ă` | `Aй'yă` |
| /aʊə/, /aʊ̯ə/ | `Aў'ă` | `Aў'wă` |
| /aj.a/ | `Aй'a` | `Aй'ya` |

This option can be used independently or together with 3.0 resyllabification.

---

## Optional Universal Gemination

Neo-CMEPA 3.0 provides a third optional setting:

```python
UNIVERSAL_GEMINATION = True
```

When enabled, the converter looks only at the **coda of the previous syllable**. If that syllable ends in a geminatable consonant, the converter tries to copy that coda consonant forward into the following syllable or same-line word.

This is intentionally not an onset-driven rule. Universal gemination does **not** take the first consonant of the next syllable and copy it backward into the previous syllable. It starts from the existing coda and goes forward from there.

This applies both inside words and across adjacent words on the same line. It never applies across line breaks, and punctuation blocks the join just as it does for the other optional cross-word repairs.

When universal gemination succeeds across a word boundary, the two words are rendered as one prosodically joined word with apostrophes and no space.

| IPA | Default output | With `UNIVERSAL_GEMINATION = True` | Reason |
|---|---|---|---|
| /ap.a/ | `Ap'a` | `Ap'pa` | coda /p/ is copied forward into a vowel-starting syllable |
| /ap.ə/ | `Ap'ă` | `Ap'pă` | bare schwa still receives the copied coda consonant |
| /al.a/ | `All'a` | `All'la` | coda /l/ is copied forward as onset plain `l`, never onset `ll` |
| /as.pa/ | `Aß'pa` | `Aß'сpa` | coda /s/ can blend with following /p/ as an `sp`-type onset |
| /ap a/ | `Ap a` | `Ap'pa` | cross-word coda copying joins the words |

### Same-syllable fallback

If copying the left coda consonant forward would create an awkward onset cluster in the next syllable, the converter does **not** force a cross-boundary geminate. Instead, when the coda spelling is a safe simple Latin-character spelling, it doubles that coda grapheme inside the **left** syllable.

This fallback does not join separate words. Word-internal syllables still remain apostrophe-separated as usual.

| IPA | Default output | With `UNIVERSAL_GEMINATION = True` | Reason |
|---|---|---|---|
| /ap.ta/ | `Ap'ta` | `App'ta` | /pt/ is not treated as a feasible following onset, so coda `p` doubles in the left syllable |
| /ap ta/ | `Ap ta` | `App ta` | same-syllable fallback occurs, but the words remain separated |
| /ak.ta/ | `Ak'ta` | `Ack'ta` | same-syllable duplicated coda `k` uses `ck`, not `kk` |
| /ak ta/ | `Ak ta` | `Ack ta` | same-syllable fallback does not create a cross-word join |

The same-syllable fallback is deliberately limited. It is allowed for safe Latin-character coda spellings such as `pp`, `bb`, `tt`, `dd`, `ck`, `gg`, `mm`, `nn`, `ßß`, `zz`, and `žž`. It is not used for non-Latin coda spellings such as `β`, `θ`, `δ`, `ш`, `ч`, `џ`, `ң`, or Cyrillic `р`. Contextual codas that already render doubled by core rules, especially coda `ff` and coda `ll`, are not doubled again. This keeps fallback doubling from creating `fff`, `lll`, onset `ll`, or other misleading spellings.

This option can be used independently or together with resyllabification and diphthong-glide gemination.

---

# Conditional syllable-initial consonant clusters

Syllable-initial /kn/ and /gn/ use `κν` and `гн`. Elsewhere /k g n/ use `k g n`. For example, /a.gna/ gives `a'гнa` and /ag.na/ gives `ag'na`. A boundary in the IPA is respected.

### Examples

| IPA | Neo-CMEPA 3.0 |
|---|---|
| /knixt/ | `Κνіkht` at line start, otherwise `κνіkht` |
| /gnat/ | `Гнat` at line start, otherwise `гнat` |
| /ka na/ | `Ka na` at line start, otherwise `ka na` |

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
- optionally resyllabify inferred syllables using 3.0 checked-vowel-biased behavior
- optionally geminate final diphthongal yod/w glides into following vowel-starting syllables
- optionally apply universal consonant gemination across syllable boundaries and same-line word boundaries
- convert tied and untied affricates equivalently
- repair unmarked high closing diphthongs such as /aɪ/ and /aʊ/
- approximate unsupported IPA symbols to the nearest useful Neo-CMEPA value where possible
- report warnings for approximations or unhandled symbols

---

# Affricates

These are explicitly recognized in both tied and untied forms.

| IPA input | Neo-CMEPA 3.0 |
|---|---|
| `tʃ`, `t͡ʃ`, `t͜ʃ`, `ʧ` | `ч` |
| `dʒ`, `d͡ʒ`, `d͜ʒ`, `ʤ` | `џ` |
| `t͡s`, `t͜s`, `ʦ` | `ts` |
| `d͡z`, `d͜z`, `ʣ` | `dz` |

---

# Approximation Policy

Neo-CMEPA 3.0 is intentionally forgiving.

If the IPA contains symbols that are not directly represented in the core Neo-CMEPA inventory, the converter approximates them to the nearest supported value whenever possible.

## Audited fallback bins

### Rhotic bin

| IPA | Approximation |
|---|---|
| /ɹ ɻ ɾ ɽ ʀ ʁ/ | `р` |

All rhotic fallbacks use Cyrillic `р` to match the primary /r/ mapping.

### Sibilant / postalveolar bin

| IPA | Approximation |
|---|---|
| /ʃ/ | `ш` |
| /ʒ/ | `ž` |
| /ʂ ɕ/ | `ш` |
| /ʐ ʑ/ | `ž` |

The voiced and voiceless sh-like series are not collapsed together.

### Vowel fallback bins

| IPA | Approximation |
|---|---|
| /ɐ/ | central open `а`; long -> `á` |
| /ɶ/ | front rounded `ö`; long -> `ő` |
| /ɒ/ | /ɔ/ territory -> `ɔ`; long -> `ò` |
| /ɘ ɜ ɞ/ | schwa territory -> `ă` |
| /e/ | /ɛ/ or /eː/ territory depending on length |
| /ɨ/ | /ɪ/ or /iː/ territory depending on length; nonsyllabic forms become yod |
| /ʉ/ | /ʊ/ or /uː/ territory depending on length; nonsyllabic forms become w-glide |
| /ɵ/ | /ɔ/ or /oː/ territory depending on length; short -> `ɔ` |
| /ʌ ʌː/ | schwa territory -> `ă` |

Precomposed `ä` and decomposed `ä` both select Cyrillic `а`. As a practical quantization, retracted `a̠`, advanced `ɑ̟`, and centralized `ɑ̈` also select that central bin. Other fine phonetic detail can still be approximated. For example, `æ̝` stays in the ash bin, and `ɤ̟` keeps `ơ`. The vowel spelling changes only when the segment is a nucleus. In `/aʊ̯/` the marked offglide is still `ў`.

### Other common consonant approximations

| IPA | Approximation |
|---|---|
| /ɡ/ | normalized to `g` |
| /c q ɢ ɟ/ | approximated to `k` or `g` territory |
| /ʈ ɖ/ | approximated to `t` / `d` |
| /ɲ ɳ/ | approximated to `n` |
| /ɮ/ | approximated to `z` |
| /ɫ/ | contextually mapped as dark-l territory: onset `l`, coda `ll` |
| /ʎ ʟ ɭ/ | approximated to contextual /l/ territory |
| /β/ | mapped to Neo-CMEPA voiced fricative `β` |
| /ɸ/ | approximated to contextual /f/ territory: onset `f`, coda `ff` |
| /ʋ ɰ/ | approximated to `w`, then rendered contextually as `w` or `ў` |
| /ʝ/ | approximated as consonantal yod `y` |
| /ɥ/ | approximated as yod + `w` |
| /ɦ/ | approximated to `h` |
| /ʔ/ | approximated to `h` |
| /χ ħ ʜ ɧ/ | approximated toward `kh` |
| syllabic consonants | rendered as `ă + consonant` |
| nonsyllabic front vowels | approximated to yod, then rendered as `й` or `y` by position |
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

## Example Neo-CMEPA 3.0 output

```text
Сwэt σɔң fall all κνіkht гнat hwéll wòрd рαιd рò'tă fá'dăр θaңk ya aй aў ža
```

This example is regression-tested against the 3.0 converter with all optional
structural repairs disabled.

---

# Usage

## Python package and command line

The converter now has an importable package and a small command-line interface.
It has no runtime dependencies beyond Python 3.9 or newer.

```bash
python -m pip install -e .
printf '/swɛt sɔŋ/' | neo-cmepa
```

Or from Python:

```python
from neo_cmepa import NeoCMEPAConverter

converter = NeoCMEPAConverter()
text, notes = converter.convert_text('/swɛt sɔŋ/')
```

Run the regression suite with:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

## Colab notebook

Open the notebook in Colab, paste IPA into the input cell, choose the 3.0 options, and run it.

The notebook will:

1. convert the input into Neo-CMEPA 3.0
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

- Set `RESYLLABIFY_OUTPUT = True` to enable 3.0 checked-vowel-biased resyllabification, including across adjacent words in the same line.
- Set `GEMINATE_DIPHTHONG_GLIDES = True` to copy final diphthongal yod/w glides before vowel-starting syllables.
- Set `UNIVERSAL_GEMINATION = True` to copy existing coda consonants forward across syllable boundaries and same-line word boundaries where feasible, with same-syllable Latin coda doubling as a fallback.
- Leave `CAPITALIZE_LINES = True` for standard 3.0 line capitalization.

---

# Scope

Neo-CMEPA 3.0 is primarily tuned for:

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

- `src/neo_cmepa/` — canonical 3.0 converter and CLI
- `tests/` — executable behavior contract
- `neo_cmepa_from_ipa.ipynb` — current standalone Colab workflow at the
  repository root for compatibility with the original public release
- `notebooks/` — mirrored current notebook for the structured project layout
- `archive/` — immediate predecessors and the separate source-phoneme branch
- `docs/PROJECT_HISTORY.md` — reconstruction and provenance
- `docs/ROADMAP.md` — unresolved empirical and engineering work
- `CHANGELOG.md` — recovered version lineage
