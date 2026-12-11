"""Neo-CMEPA 4.0 alpha converter from standard IPA.

A deliberately nonstandard IPA-to-control-orthography converter tuned for
stable sung output in generative singing systems.
"""

import re
import unicodedata


class NeoCMEPAConverter:
    VERSION = '4.0.0a1'
    IPA_DELIMS = {'/', '[', ']', '⟨', '⟩', '‿'}
    STRESS_MARKS = {'ˈ', 'ˌ', '‖', '¦', 'ʼ'}
    SYL_MARKS = {'.', '·', '|'}
    LENGTH_MARKS = {'ː', ':'}
    HALF_LENGTH_MARKS = {'ˑ'}
    MODIFIER_LETTERS = {'ʲ', 'ʷ', 'ʰ', 'ˠ', 'ˤ'}
    SUPRASEGMENTALS = {'˥', '˦', '˧', '˨', '˩', 'ꜛ', 'ꜜ'}
    EDGE_PUNCT = {',', '.', ';', '!', '?', '(', ')', '{', '}', '“', '”', '‘', '’', '…', '"'}

    MULTI_PATTERNS = [
        ('t͡ʃ', 't͡ʃ'), ('t͜ʃ', 't͡ʃ'), ('ʧ', 't͡ʃ'), ('tʃ', 't͡ʃ'),
        ('d͡ʒ', 'd͡ʒ'), ('d͜ʒ', 'd͡ʒ'), ('ʤ', 'd͡ʒ'), ('dʒ', 'd͡ʒ'),
        ('t͡s', 't͡s'), ('t͜s', 't͡s'), ('ʦ', 't͡s'),
        ('d͡z', 'd͡z'), ('d͜z', 'd͡z'), ('ʣ', 'd͡z')
    ]

    VOWELS = {
        'a', 'ä', 'ɑ', 'ɐ', 'æ', 'ɒ', 'ɶ',
        'e', 'ɛ', 'œ', 'ɘ', 'ɜ', 'ɞ', 'ʌ', 'ø',
        'i', 'ɪ', 'y', 'ʏ', 'ɨ', 'ʉ',
        'o', 'ɔ', 'ɵ', 'ɤ',
        'u', 'ʊ', 'ɯ',
        'ə'
    }

    # Front/back-ish bins are used only for nonsyllabic-vowel glide repair.
    # 2.9 retains the audited ʉ behavior on the w-side, while leaving front rounded y/ʏ
    # on the yod-side.
    FRONT_VOWELS = {'i', 'ɪ', 'y', 'ʏ', 'ɨ', 'e', 'ɛ', 'ø', 'œ', 'ɶ'}
    BACKISH_VOWELS = {'u', 'ʊ', 'ɯ', 'ʉ', 'o', 'ɔ', 'ɵ', 'ɤ', 'ɒ'}

    # Unmarked closing diphthongs in sloppy IPA are treated the same way
    # as explicitly non-syllabic vowel offglides: nucleus + consonantal glide.
    # Keep these narrower than FRONT_VOWELS/BACKISH_VOWELS so ordinary adjacent
    # mid-vowel sequences are not reinterpreted unless IPA marks them non-syllabic.
    CLOSING_YOD_OFFGLIDES = {'i', 'ɪ', 'y', 'ʏ', 'ɨ'}
    CLOSING_W_OFFGLIDES = {'u', 'ʊ', 'ɯ', 'ʉ'}

    LEGAL_ONSETS_2 = {
        ('p', 'r'), ('b', 'r'), ('t', 'r'), ('d', 'r'), ('k', 'r'), ('g', 'r'), ('f', 'r'), ('v', 'r'),
        ('θ', 'r'), ('ð', 'r'), ('ʃ', 'r'), ('x', 'r'), ('h', 'r'), ('t͡ʃ', 'r'), ('d͡ʒ', 'r'),
        ('p', 'l'), ('b', 'l'), ('k', 'l'), ('g', 'l'), ('f', 'l'), ('s', 'l'),
        ('k', 'l'), ('g', 'l'),
        ('s', 'p'), ('s', 't'), ('s', 'k'), ('s', 'm'), ('s', 'n'), ('s', 'w'),
        ('k', 'w'), ('g', 'w'), ('h', 'w'), ('t', 'w'), ('d', 'w'),
        ('m', 'j'), ('n', 'j'), ('k', 'j'), ('g', 'j'), ('f', 'j'), ('v', 'j')
    }

    LEGAL_ONSETS_3 = {
        ('s', 'p', 'r'), ('s', 't', 'r'), ('s', 'k', 'r'),
        ('s', 'p', 'l'), ('s', 'k', 'w'), ('s', 't', 'w')
    }

    # Belts mark voiceless lateral fricatives at several places of articulation.
    BELTED_LATERALS = {'ɬ', 'ꞎ', '𝼆', '𝼄', '𝼓'}
    LATERAL_BASES = BELTED_LATERALS | {'l', 'ɫ', 'ɭ', 'ʎ', 'ʟ', 'ɺ', 'ɮ'}

    HISTORICAL_INITIAL_BREAKS = set()

    # Optional 2.9 universal gemination is coda-driven.
    # It looks only at a consonant that is already in the coda of the left
    # syllable/word and copies that consonant forward into the following syllable
    # or word when the resulting onset is Middle-English-plausible. It never
    # chooses a consonant from the following onset and copies it backward.
    UNIVERSAL_GEMINATABLE_TOKENS = {
        'p', 'b', 't', 'd', 'k', 'g', 'f', 'ɸ', 'v',
        'θ', 'ð', 's', 'ɬ', 'z', 'ʃ', 'ʒ', 't͡ʃ', 'd͡ʒ',
        'm', 'n', 'ɲ', 'ɳ', 'ŋ', 'l', 'ɫ', 'ʎ', 'ʟ', 'ɭ',
        'r', 'ɹ', 'ɻ', 'ɾ', 'ɽ', 'ʀ', 'ʁ'
    }

    # Same-syllable fallback is deliberately graphic and conservative: only
    # ordinary Latin output letters are doubled in the coda syllable. Contextual
    # Neo-CMEPA codas that already render as doubled/non-Latin forms, such as
    # coda f -> ff, coda l -> ll, s -> σ, and r -> ր, are not given extra
    # fallback spelling. Same-syllable k becomes ck, not kk.
    SAME_SYLLABLE_LATIN_GEMINATION_PREFIX = {
        'p': 'p', 'b': 'b', 't': 't', 'd': 'd', 'k': 'c',
        'm': 'm', 'n': 'n', 'ɲ': 'n', 'ɳ': 'n',
        'z': 'z'
    }

    EXACT_CONSONANTS = {
        'p': 'p', 'b': 'b', 't': 't', 'd': 'd', 'k': 'k', 'g': 'ґ',
        'f': 'f', 'v': 'վ', 'm': 'm', 'n': 'n', 'ŋ': 'ң', 'l': 'l', 'r': 'ր', 'ɹ': 'r', 'ɻ': 'r',
        'w': 'w', 'ʍ': 'hw', 'j': 'y', 's': 'σ', 'z': 'z', 'h': 'h',
        'θ': 'θ', 'ð': 'δ', 'ʃ': 'ş', 'ʒ': 'ժ',
        't͡ʃ': 'ч', 'tʃ': 'ч', 'ʧ': 'ч',
        'd͡ʒ': 'џ', 'dʒ': 'џ', 'ʤ': 'џ',
        'x': 'kh', 'ç': 'χ', 'ɣ': 'ɠ', 'ɬ': 'лх'
    }

    APPROX_CONSONANTS = {
        'c': ('k', "Approximated IPA 'c' to 'k'."),
        'q': ('k', "Approximated IPA 'q' to 'k'."),
        'ɢ': ('ґ', "Approximated uvular stop 'ɢ' to 'ґ'."),
        'ʈ': ('t', "Approximated retroflex stop 'ʈ' to 't'."),
        'ɖ': ('d', "Approximated retroflex stop 'ɖ' to 'd'."),
        'ɟ': ('ґ', "Approximated palatal stop 'ɟ' to 'ґ'."),
        'ɡ': ('ґ', "Mapped IPA 'ɡ' to 'ґ'."),
        'χ': ('kh', "Approximated uvular fricative 'χ' to 'kh'."),
        'ħ': ('kh', "Approximated pharyngeal fricative 'ħ' to 'kh'."),
        'ʜ': ('kh', "Approximated voiceless epiglottal/fricative-like 'ʜ' to 'kh'."),
        'ɧ': ('kh', "Approximated 'ɧ' to 'kh'."),
        'ʂ': ('ş', "Approximated voiceless retroflex fricative 'ʂ' to 'ş'."),
        'ɕ': ('ş', "Approximated voiceless alveolo-palatal fricative 'ɕ' to 'ş'."),
        'ʐ': ('ժ', "Approximated voiced retroflex fricative 'ʐ' to 'ժ'."),
        'ʑ': ('ժ', "Approximated voiced alveolo-palatal fricative 'ʑ' to 'ժ'."),
        't͡s': ('tσ', "Rendered affricate 't͡s' with t and a positional Greek sigma."),
        'd͡z': ('dz', "Rendered affricate 'd͡z' as digraph 'dz'."),
        'β': ('β', "Mapped IPA bilabial fricative 'β' to Neo-CMEPA voiced fricative beta 'β'."),
        'ɸ': ('f', "Approximated bilabial fricative 'ɸ' to contextual Neo-CMEPA /f/."),
        'ʋ': ('w', "Approximated labiodental approximant 'ʋ' to 'w'."),
        'ʝ': ('y', "Approximated voiced palatal fricative 'ʝ' to Latin 'y'."),
        'ɦ': ('h', "Approximated breathy 'ɦ' to 'h'."),
        'ʔ': ('h', "Approximated glottal stop 'ʔ' to 'h'."),
        'ɲ': ('n', "Approximated palatal nasal 'ɲ' to 'n'."),
        'ɳ': ('n', "Approximated retroflex nasal 'ɳ' to 'n'."),
        'ɾ': ('ր', "Approximated flap 'ɾ' to Armenian 'ր'."),
        'ɽ': ('ր', "Approximated retroflex flap 'ɽ' to Armenian 'ր'."),
        'ʀ': ('р', "Approximated uvular trill 'ʀ' to Cyrillic 'р'."),
        'ʁ': ('р', "Approximated uvular fricative 'ʁ' to Cyrillic 'р'."),
        'ɮ': ('z', "Approximated voiced lateral fricative 'ɮ' to 'z'."),
        'ɫ': ('l', "Mapped dark l 'ɫ' through the Middle-English coda heuristic: onset 'l', coda 'll'."),
        'ʎ': ('l', "Approximated palatal lateral 'ʎ' to contextual Neo-CMEPA /l/."),
        'ʟ': ('l', "Approximated velar lateral 'ʟ' to contextual Neo-CMEPA /l/."),
        'ɭ': ('l', "Approximated retroflex lateral 'ɭ' to contextual Neo-CMEPA /l/."),
        'ɓ': ('b', "Approximated implosive 'ɓ' to 'b'."),
        'ɗ': ('d', "Approximated implosive 'ɗ' to 'd'."),
        'ʄ': ('ґ', "Approximated implosive 'ʄ' to 'ґ'."),
        'ɠ': ('ґ', "Approximated implosive 'ɠ' to 'ґ'."),
        'ʛ': ('ґ', "Approximated implosive 'ʛ' to 'ґ'.")
    }

    def __init__(self):
        self.warnings = []
        self._seen = set()

    def note(self, message):
        if message not in self._seen:
            self._seen.add(message)
            self.warnings.append(message)

    def convert_text(
        self,
        text,
        *,
        resyllabify_output=False,
        geminate_diphthong_glides=False,
        universal_gemination=False,
        capitalize_lines=True,
        strict_diphthongs=False,
        no_syllabification=False,
    ):
        """Convert IPA text into Neo-CMEPA.

        Args:
            text: IPA text. Marked and inferred closing offglides stay with
                the preceding vowel during syllabification. Line breaks, stanza breaks,
                and spacing are preserved unless a cross-word repair joins words.
                Fully square-bracketed lines pass through verbatim unless they
                make up more than half of the nonblank lines in the input.
            resyllabify_output: When True, use the 2.9 checked-vowel-biased
                syllabifier instead of plain Maximum Onset Principle. Short
                non-schwa open-syllable repair may also pull an initial consonant
                across a word boundary inside a line, joining the two rendered
                words with an apostrophe. Long-monophthong repair is word-internal
                only.
            geminate_diphthong_glides: When True, an unmarked intervocalic /j w/
                supplies both coda and onset spellings. A final /j/ or /w/ offglide
                before a vowel-starting next syllable is repeated as consonantal
                y/w at that next syllable onset. Across word boundaries, the
                joined sequence is rendered as one prosodic word.
            universal_gemination: When True, an existing coda consonant is
                copied forward across a syllable or same-line word boundary when
                Middle-English-like onset phonotactics allow it. If the next
                syllable begins with an incompatible consonant cluster, safe
                Latin coda graphemes may be doubled inside the left syllable
                instead; same-syllable k becomes ck rather than kk.
            strict_diphthongs: Treat each syllabic vowel as a nucleus. Use /j w/
                or explicitly nonsyllabic vowels for glides.
            no_syllabification: Ignore input syllable marks, omit output syllable
                separators, preserve whitespace, and suppress optional consonant
                gemination except for glide copying. Coda and intervocalic /f l/
                retain their ff/ll spellings. Inferred syllables still guide
                contextual spellings.
            capitalize_lines: When True, capitalize the first alphabetic
                character of every output line.
        """
        self.warnings = []
        self._seen = set()

        converted = self.convert_text_structural(
            text,
            capitalize_lines=capitalize_lines,
            resyllabify_output=resyllabify_output,
            geminate_diphthong_glides=geminate_diphthong_glides,
            universal_gemination=universal_gemination,
            strict_diphthongs=strict_diphthongs,
            no_syllabification=no_syllabification,
        )

        return converted, self.warnings

    def capitalize_first_word_each_line(self, text):
        lines = text.split('\n')
        return '\n'.join(self.capitalize_first_word(line) for line in lines)

    def capitalize_first_word(self, line):
        for i, ch in enumerate(line):
            if ch.isalpha():
                # Preserve the trial vowels and an isolated word-final sigma.
                if ch in {'ɪ', 'ɛ', 'ς'} or (ch == 'α' and not line.startswith('αι', i)):
                    return line
                return line[:i] + ch.upper() + line[i + 1:]
        return line

    @staticmethod
    def is_bracketed_line(line):
        content = line.strip()
        if not (content.startswith('[') and content.endswith(']')):
            return False
        depth = 0
        for ch in content:
            if ch == '[':
                depth += 1
            elif ch == ']':
                depth -= 1
                if depth < 0:
                    return False
            elif depth == 0 and not ch.isspace():
                return False
        return depth == 0

    def convert_text_structural(self, text, *, capitalize_lines=False, **options):
        lines = text.splitlines(keepends=True)
        bracketed = {i for i, line in enumerate(lines) if self.is_bracketed_line(line)}
        if 2 * len(bracketed) > sum(bool(line.strip()) for line in lines):
            bracketed.clear()

        for i, line in enumerate(lines):
            if i in bracketed:
                continue
            converted = self.convert_line_structural(unicodedata.normalize('NFC', line), **options)
            lines[i] = self.capitalize_first_word(converted) if capitalize_lines else converted
        return ''.join(lines)

    def convert_line_structural(self, line, *, resyllabify_output=False, geminate_diphthong_glides=False,
                                universal_gemination=False, strict_diphthongs=False, no_syllabification=False):
        word_options = dict(
            resyllabify_output=resyllabify_output,
            geminate_diphthong_glides=geminate_diphthong_glides,
            universal_gemination=universal_gemination,
            strict_diphthongs=strict_diphthongs,
            no_syllabification=no_syllabification,
        )
        entries = []
        # A single internal period is an IPA syllable boundary. Punctuation
        # between written words ends the word even when there is no space.
        for part in re.split(r'(\s+|\.{2,}|[,;!?…“”‘’"(){}]+)', line):
            if not part:
                continue
            if part.isspace():
                entries.append({'kind': 'sep', 'text': part})
                continue
            if all(ch in self.EDGE_PUNCT for ch in part):
                entries.append({'kind': 'raw', 'text': part})
                continue
            word_entry = self.parse_chunk_structure(part, **word_options)
            if word_entry is None:
                rendered = self.convert_chunk(part, **word_options)
                word_entry = {'kind': 'raw', 'text': rendered}
            entries.append(word_entry)

        self.apply_cross_word_repairs(
            entries,
            resyllabify_output=resyllabify_output and not no_syllabification,
            geminate_diphthong_glides=geminate_diphthong_glides,
            universal_gemination=universal_gemination and not no_syllabification,
            preserve_spacing=no_syllabification,
        )
        return ''.join(self.render_entry(e, no_syllabification=no_syllabification) for e in entries)

    def parse_chunk_structure(self, chunk, **options):
        if chunk == '':
            return {'kind': 'word', 'leading': '', 'trailing': '', 'syllables': [], 'join_prev': False}

        # Hyphen/dash compounds are converted piecewise, but they do not
        # participate in cross-word resyllabification because the dash already
        # carries visible boundary information.
        if re.search(r'[—–-]', chunk):
            return None

        leading, core, trailing = self.split_chunk_edges(chunk)
        if not core:
            return {'kind': 'raw', 'text': leading + trailing}

        syllables = self.prepare_syllables(core, **options)
        return {
            'kind': 'word',
            'leading': leading,
            'trailing': trailing,
            'syllables': syllables,
            'join_prev': False,
        }

    def split_chunk_edges(self, chunk):
        leading = ''
        trailing = ''
        core = chunk

        while core and core[0] in self.IPA_DELIMS:
            core = core[1:]
        while core and core[-1] in self.IPA_DELIMS:
            core = core[:-1]

        while core and core[0] in self.EDGE_PUNCT:
            leading += core[0]
            core = core[1:]
        while core and core[-1] in self.EDGE_PUNCT:
            trailing = core[-1] + trailing
            core = core[:-1]

        while core and core[0] in self.IPA_DELIMS:
            core = core[1:]
        while core and core[-1] in self.IPA_DELIMS:
            core = core[:-1]

        return leading, core, trailing

    def render_entry(self, entry, *, no_syllabification=False):
        if entry['kind'] in {'sep', 'raw'}:
            return entry['text']
        core = self.render_word(entry['syllables'], no_syllabification, word_final=not entry.get('join_next'))
        if entry.get('join_prev') and core:
            core = "'" + core
        return entry['leading'] + core + entry['trailing']

    def apply_cross_word_repairs(self, entries, *, resyllabify_output=False, geminate_diphthong_glides=False, universal_gemination=False, preserve_spacing=False):
        for i in range(0, len(entries) - 2):
            left = entries[i]
            sep = entries[i + 1]
            right = entries[i + 2]
            if not (
                left.get('kind') == 'word'
                and sep.get('kind') == 'sep'
                and right.get('kind') == 'word'
                and sep.get('text', '').isspace()
            ):
                continue

            # Punctuation/delimiters block prosodic joining.
            if left.get('trailing') or right.get('leading'):
                continue
            if any(ch in '\r\v\f\x1c\x1d\x1e\x85\u2028\u2029' for ch in sep['text']):
                continue
            if not left.get('syllables') or not right.get('syllables'):
                continue

            joined = False
            if resyllabify_output and self.move_initial_consonant_across_word_boundary(left, right):
                joined = True
                self.note('2.9 resyllabification moved a consonant across a word boundary and joined the words prosodically.')

            if geminate_diphthong_glides and self.geminate_glide_across_word_boundary(left, right):
                joined = True
                self.note('Copied a word-final glide into the following vowel-starting word.')

            if universal_gemination:
                gemination_result = self.universal_gemination_across_word_boundary(left, right)
                if gemination_result == 'across':
                    joined = True
                    self.note('2.9 universal gemination copied a coda consonant forward across a word boundary and joined the words prosodically.')
                elif gemination_result == 'same':
                    self.note('2.9 universal gemination used same-syllable Latin coda doubling at a word boundary without joining the words.')

            if joined and not preserve_spacing:
                sep['text'] = ''
                left['join_next'] = True
                right['join_prev'] = True

    def move_initial_consonant_across_word_boundary(self, left, right):
        left_syll = left['syllables'][-1]
        right_syll = right['syllables'][0]

        # Cross-word resyllabification is intentionally narrower than
        # word-internal resyllabification. 2.9 only lets short non-schwa
        # open syllables pull a following consonant across a word boundary.
        # Long monophthongs may prefer a coda inside a word, but they do not
        # trigger cross-word movement because that can create worse isolated-
        # vowel outcomes in phrases such as /meː toː ðə/.
        if not self.syllable_wants_cross_word_coda(left_syll):
            return False
        onset_len = self.initial_onset_len(right_syll)
        if onset_len <= 0:
            return False

        moved = right_syll.pop(0)
        left_syll.append(moved)
        return True

    def geminate_glide_across_word_boundary(self, left, right):
        left_syll = left['syllables'][-1]
        right_syll = right['syllables'][0]
        glide = self.final_diphthong_glide(left_syll)
        if not glide or not self.starts_with_vowel(right_syll):
            return False
        right_syll.insert(0, {'token': glide, 'vowel': False, 'long': False})
        return True

    def universal_gemination_across_word_boundary(self, left, right):
        left_syll = left['syllables'][-1]
        right_syll = right['syllables'][0]
        return self.apply_universal_gemination_to_boundary(left_syll, right_syll)

    def apply_universal_gemination_between_syllables(self, syllables):
        for i in range(len(syllables) - 1):
            result = self.apply_universal_gemination_to_boundary(syllables[i], syllables[i + 1])
            if result == 'across':
                self.note('2.9 universal gemination copied a coda consonant forward across a syllable boundary.')
            elif result == 'same':
                self.note('2.9 universal gemination used same-syllable Latin coda doubling where cross-boundary gemination was not phonotactically feasible.')
        return syllables

    def apply_universal_gemination_to_boundary(self, left_syll, right_syll):
        # Coda-driven only: choose the consonant already at the right edge of
        # the left syllable. Never choose an onset consonant from the right syllable
        # and never copy anything backward into the left coda.
        coda_unit = self.final_universal_gemination_coda(left_syll)
        if coda_unit is None:
            return False

        copy_status = self.can_copy_coda_to_right_onset(coda_unit, right_syll)
        if copy_status is True:
            right_syll.insert(0, self.clone_consonant_unit(coda_unit))
            return 'across'
        if copy_status == 'already':
            return False

        if self.apply_same_syllable_latin_gemination(coda_unit):
            return 'same'

        return False

    def final_universal_gemination_coda(self, syll):
        last_vowel_idx = None
        for i, unit in enumerate(syll):
            if unit.get('vowel'):
                last_vowel_idx = i
        if last_vowel_idx is None:
            return None

        for unit in reversed(syll[last_vowel_idx + 1:]):
            if unit.get('vowel') or unit.get('literal'):
                continue
            if unit.get('universal_same_geminated'):
                return None
            if unit['token'] not in self.UNIVERSAL_GEMINATABLE_TOKENS:
                return None
            return unit
        return None

    def can_copy_coda_to_right_onset(self, coda_unit, right_syll):
        norm_coda = self.gemination_phonotactic_token(coda_unit['token'])
        right_onset = self.initial_onset_tokens(right_syll)
        norm_onset = [self.gemination_phonotactic_token(t) for t in right_onset]

        # A vowel-starting syllable, including bare schwa, can always receive the
        # copied coda consonant as its onset.
        if not norm_onset:
            return True

        # If the next syllable already starts with the same consonant, the
        # boundary is already geminate. Do not create a third consonant or a
        # same-syllable fallback.
        if norm_onset[0] == norm_coda:
            return 'already'

        candidate = tuple([norm_coda] + norm_onset)
        if len(candidate) == 1:
            return True
        if len(candidate) == 2:
            return candidate in self.LEGAL_ONSETS_2
        if len(candidate) == 3:
            return candidate in self.LEGAL_ONSETS_3
        return False

    def initial_onset_tokens(self, syll):
        tokens = []
        for unit in syll:
            if unit.get('vowel'):
                break
            if unit.get('literal'):
                break
            tokens.append(unit['token'])
        return tokens

    def gemination_phonotactic_token(self, token):
        if token == 'ɡ':
            return 'g'
        if token in {'ɸ'}:
            return 'f'
        if token in {'ɲ', 'ɳ'}:
            return 'n'
        if token in {'ɫ', 'ʎ', 'ʟ', 'ɭ'}:
            return 'l'
        if token in {'ɹ', 'ɻ', 'ɾ', 'ɽ', 'ʀ', 'ʁ'}:
            return 'r'
        return token

    def clone_consonant_unit(self, unit):
        return {'token': unit['token'], 'vowel': False, 'long': False}

    def apply_same_syllable_latin_gemination(self, unit):
        prefix = self.SAME_SYLLABLE_LATIN_GEMINATION_PREFIX.get(unit['token'])
        if not prefix:
            return False
        unit['prefix'] = unit.get('prefix', '') + prefix
        unit['universal_same_geminated'] = True
        return True

    def convert_chunk(self, chunk, **options):
        if chunk == '':
            return chunk

        pieces = re.split(r'([—–-])', chunk)
        if len(pieces) > 1:
            rebuilt = []
            for p in pieces:
                if p in {'—', '–', '-'}:
                    rebuilt.append(p)
                else:
                    rebuilt.append(self.convert_chunk(p, **options))
            return ''.join(rebuilt)

        leading, core, trailing = self.split_chunk_edges(chunk)
        return leading + self.convert_word(core, **options) + trailing

    def convert_word(self, word, *, no_syllabification=False, **options):
        syllables = self.prepare_syllables(word, no_syllabification=no_syllabification, **options)
        return self.render_word(syllables, no_syllabification)

    def render_word(self, syllables, no_syllabification, *, word_final=True):
        separator = '' if no_syllabification else "'"
        rendered = []
        previous_ends_in_vowel = False
        for syllable in syllables:
            if syllable:
                rendered.append(self.render_syllable(
                    syllable, after_vowel=no_syllabification and previous_ends_in_vowel,
                ))
                previous_ends_in_vowel = syllable[-1]['vowel']
        word = separator.join(rendered)
        if word_final and word.endswith('σ'):
            return word[:-1] + 'ς'
        return word

    def prepare_syllables(self, word, *, resyllabify_output=False, geminate_diphthong_glides=False,
                          universal_gemination=False, strict_diphthongs=False, no_syllabification=False):
        if no_syllabification:
            word = ''.join(ch for ch in word if ch not in self.SYL_MARKS)
        tokens = self.insert_historical_boundaries(self.tokenize_word(word))
        units = self.tokens_to_units(tokens, strict_diphthongs=strict_diphthongs)
        if geminate_diphthong_glides:
            # Reserve a bare intervocalic glide for the left nucleus before
            # maximum onset can take it. Explicit boundaries interrupt the triple.
            for left, glide, right in zip(units, units[1:], units[2:]):
                if left['vowel'] and glide['token'] in {'j', 'w'} and right['vowel']:
                    glide['offglide'] = True
        syllables = self.syllabify(units, resyllabify_output=resyllabify_output and not no_syllabification,
                                  strict_diphthongs=strict_diphthongs)
        if geminate_diphthong_glides:
            syllables = self.geminate_glides_between_syllables(syllables)
        if universal_gemination and not no_syllabification:
            syllables = self.apply_universal_gemination_between_syllables(syllables)
        return syllables

    def tokenize_word(self, word):
        tokens = []
        i = 0
        while i < len(word):
            matched = False
            for raw, canon in self.MULTI_PATTERNS:
                if word.startswith(raw, i):
                    tokens.extend(self.normalize_token(canon))
                    i += len(raw)
                    matched = True
                    break
            if matched:
                continue

            ch = word[i]

            if ch in self.IPA_DELIMS or ch in self.STRESS_MARKS or ch in self.SUPRASEGMENTALS:
                if ch in self.SUPRASEGMENTALS:
                    self.note('Tone or suprasegmental marks were ignored.')
                i += 1
                continue

            if ch == "'":
                i += 1
                continue

            if ch in self.SYL_MARKS:
                tokens.append('|')
                i += 1
                continue

            if ch in self.LENGTH_MARKS:
                tokens.append(':')
                i += 1
                continue

            if ch in self.HALF_LENGTH_MARKS:
                tokens.append(':')
                self.note("Half-length mark 'ˑ' was treated as length.")
                i += 1
                continue

            j = i + 1
            while j < len(word) and unicodedata.combining(word[j]):
                j += 1
            while j < len(word) and word[j] in self.MODIFIER_LETTERS:
                j += 1

            tok = word[i:j]
            tokens.extend(self.normalize_token(tok))
            i = j

        return tokens

    def normalize_token(self, tok):
        if tok == '':
            return []

        if tok in {'t͡s', 'd͡z', 't͡ʃ', 'd͡ʒ'}:
            return [tok]

        if tok in {'ɚ', 'ɝ'}:
            self.note("R-colored schwa was rendered as 'ə' + the rhotic approximant 'ɹ'.")
            return ['ə', 'ɹ']

        # Read the voicing mark before generic diacritic stripping. Keep the
        # other marks for normal processing (e.g. syllabic or labialized l̥).
        base, marks = tok[0], tok[1:]
        if base in self.LATERAL_BASES and ('̥' in marks or '̊' in marks):
            tok = 'ɬ' + marks.replace('̥', '').replace('̊', '')
        elif base in self.BELTED_LATERALS:
            if '̬' in marks:
                tok = 'ɮ' + marks.replace('̬', '')
            else:
                tok = 'ɬ' + marks

        syllabic = '̩' in tok
        # The above-form nonsyllabic mark can compose with i/u under NFC.
        decomposed = unicodedata.normalize('NFD', tok)
        if decomposed[0] in self.VOWELS or '̑' in decomposed:
            tok = decomposed

        # Resolve open-vowel position before the remaining phonetic detail is
        # discarded. Treat a retracted front /a/ or advanced back /ɑ/ as central.
        base, marks = tok[0], tok[1:]
        if base in {'a', 'ɑ'}:
            central_marks = {'̈', '̠' if base == 'a' else '̟'}
            if any(mark in central_marks for mark in marks):
                tok = 'ä' + ''.join(mark for mark in marks if mark not in central_marks)
        nonsyllabic = '̯' in tok or '̑' in tok
        palatal = 'ʲ' in tok
        labial = 'ʷ' in tok
        aspirated = 'ʰ' in tok
        pharyngealized = 'ˤ' in tok or 'ˠ' in tok

        if aspirated:
            self.note('Aspiration marks were ignored.')
        if pharyngealized:
            self.note('Secondary articulation marks such as velarization/pharyngealization were ignored or approximated.')

        if any(unicodedata.combining(c) for c in tok if c not in {'̩', '̯', '̑'}):
            self.note('Combining IPA diacritics were stripped or approximated.')

        stripped = ''.join(c for c in tok if not unicodedata.combining(c) and c not in self.MODIFIER_LETTERS)

        if stripped == '':
            return []

        if stripped == 'ɡ':
            self.note("Normalized IPA 'ɡ' to 'g'.")
            stripped = 'g'

        if stripped == 'ɰ':
            self.note("Approximated velar approximant 'ɰ' as a positional w-glide.")
            stripped = 'w'

        if stripped == 'ʋ':
            self.note("Approximated labiodental approximant 'ʋ' to 'w'.")
            stripped = 'w'

        if stripped == 'ɥ':
            self.note("Approximated labial-palatal approximant 'ɥ' as yod + w.")
            return ['j', 'w']

        if nonsyllabic:
            if stripped in self.FRONT_VOWELS:
                self.note('A nonsyllabic front vowel was approximated to yod.')
                return ['j̯']
            if stripped in self.BACKISH_VOWELS:
                self.note('A nonsyllabic back vowel was approximated to glide w.')
                return ['w̯']

        if syllabic and stripped not in self.VOWELS:
            self.note('Syllabic consonants were rendered as schwa + consonant.')
            base = stripped
            out = ['ə', base]
            if palatal:
                out.append('j')
            if labial:
                out.append('w')
            return out

        out = [stripped]
        if palatal:
            self.note('Palatalization was approximated by adding yod.')
            out.append('j')
        if labial:
            self.note('Labialization was approximated by adding glide w.')
            out.append('w')
        return out

    def insert_historical_boundaries(self, tokens):
        if not tokens:
            return tokens
        out = []
        for i, tok in enumerate(tokens):
            out.append(tok)
            if tok == '|':
                continue
            if i + 1 < len(tokens):
                nxt = tokens[i + 1]
                prev_is_boundary = (i == 0 or tokens[i - 1] == '|')
                if prev_is_boundary and (tok, nxt) in self.HISTORICAL_INITIAL_BREAKS:
                    out.append('|')
        return out

    def tokens_to_units(self, tokens, *, strict_diphthongs=False):
        units = []
        for tok in tokens:
            if tok == ':':
                if units and units[-1]['vowel']:
                    units[-1]['long'] = True
                else:
                    self.note('A length mark not attached to a vowel was ignored.')
                continue
            if tok == '|':
                units.append({'token': '|', 'vowel': False, 'long': False})
                continue
            if tok in {'j̯', 'w̯'}:
                # A nonsyllabic vowel before a nucleus can also be an onglide.
                attached = bool(units and units[-1]['vowel'])
                units.append({'token': tok[0], 'vowel': False, 'long': False, 'offglide': attached})
                continue
            units.append({'token': tok, 'vowel': tok in self.VOWELS, 'long': False})
        return units if strict_diphthongs else self.repair_sloppy_closing_diphthongs(units)

    def repair_sloppy_closing_diphthongs(self, units):
        if not units:
            return units

        repaired = []
        i = 0
        while i < len(units):
            unit = units[i]
            if (
                i + 1 < len(units)
                and unit['vowel']
                and units[i + 1]['vowel']
                and self.is_sloppy_closing_offglide(unit['token'], units[i + 1]['token'], units[i + 1]['long'])
            ):
                offglide = units[i + 1]['token']
                glide = self.closing_glide_for_vowel(offglide)
                repaired.append(unit)
                repaired.append({'token': glide, 'vowel': False, 'long': False, 'offglide': True})
                self.note(f"Interpreted unmarked closing diphthong {unit['token'] + offglide!r} as vowel + glide {glide!r}.")
                i += 2
                continue

            repaired.append(unit)
            i += 1

        return repaired

    def is_sloppy_closing_offglide(self, nucleus, offglide, offglide_long=False):
        if offglide_long:
            return False
        if offglide in self.CLOSING_YOD_OFFGLIDES:
            return nucleus not in self.CLOSING_YOD_OFFGLIDES
        if offglide in self.CLOSING_W_OFFGLIDES:
            return nucleus not in self.CLOSING_W_OFFGLIDES
        return False

    def closing_glide_for_vowel(self, vowel):
        if vowel in self.CLOSING_YOD_OFFGLIDES:
            return 'j'
        if vowel in self.CLOSING_W_OFFGLIDES:
            return 'w'
        return vowel

    def syllabify(self, units, *, resyllabify_output=False, strict_diphthongs=False):
        """Honor explicit boundaries and attach falling offglides before assigning onsets."""
        if any(u['token'] == '|' for u in units):
            sylls = []
            cur = []
            for u in units:
                if u['token'] == '|':
                    if cur:
                        sylls.extend(self.syllabify(cur, resyllabify_output=resyllabify_output, strict_diphthongs=strict_diphthongs))
                        cur = []
                else:
                    cur.append(u)
            if cur:
                sylls.extend(self.syllabify(cur, resyllabify_output=resyllabify_output, strict_diphthongs=strict_diphthongs))
            return sylls if sylls else [[]]

        nuclei = []
        i = 0
        while i < len(units):
            if units[i]['vowel']:
                j = i + 1
                while not strict_diphthongs and j < len(units) and units[j]['vowel']:
                    j += 1
                while j < len(units) and units[j].get('offglide'):
                    j += 1
                nuclei.append((i, j))
                i = j
            else:
                i += 1

        if not nuclei:
            return [units]

        syllables = []
        onset = units[:nuclei[0][0]]

        for idx, (start, end) in enumerate(nuclei):
            current = onset + units[start:end]
            if idx < len(nuclei) - 1:
                next_start = nuclei[idx + 1][0]
                cluster = units[end:next_start]
                onset_len = self.choose_onset_len(
                    [u['token'] for u in cluster],
                    prefer_coda=resyllabify_output and self.syllable_wants_extra_coda(current),
                )
                coda = cluster[:-onset_len] if onset_len else cluster
                onset = cluster[-onset_len:] if onset_len else []
                current += coda
                syllables.append(current)
            else:
                current += units[end:]
                syllables.append(current)

        return syllables

    def choose_onset_len(self, cluster_tokens, *, prefer_coda=False):
        if not cluster_tokens:
            return 0
        max_len = min(3, len(cluster_tokens))
        legal_lengths = []
        for n in range(max_len, 0, -1):
            suffix = tuple(cluster_tokens[-n:])
            if self.is_legal_onset(suffix):
                legal_lengths.append(n)
        if not legal_lengths:
            return 0 if prefer_coda else 1
        if prefer_coda and len(cluster_tokens) > 0:
            for n in legal_lengths:
                if n < len(cluster_tokens):
                    return n
            return 0
        return legal_lengths[0]

    def syllable_wants_extra_coda(self, syll):
        vowels = [i for i, u in enumerate(syll) if u['vowel']]
        if len(vowels) != 1:
            return False
        vowel_idx = vowels[0]
        vowel = syll[vowel_idx]
        # Already has a coda or offglide after the nucleus.
        if any(not u['vowel'] for u in syll[vowel_idx + 1:]):
            return False
        if not vowel['long']:
            return vowel['token'] != 'ə'
        return not self.has_diphthong_glide_after_vowel(syll, vowel_idx)

    def syllable_wants_cross_word_coda(self, syll):
        vowels = [i for i, u in enumerate(syll) if u['vowel']]
        if len(vowels) != 1:
            return False
        vowel_idx = vowels[0]
        vowel = syll[vowel_idx]

        # Cross-word movement is only for short non-schwa vowels that are still
        # open. Long monophthongs are repaired only inside a word.
        if vowel['long'] or vowel['token'] == 'ə':
            return False
        if any(not u['vowel'] for u in syll[vowel_idx + 1:]):
            return False
        return True

    def has_diphthong_glide_after_vowel(self, syll, vowel_idx):
        return any(u['token'] in {'j', 'w'} for u in syll[vowel_idx + 1:])

    def initial_onset_len(self, syll):
        n = 0
        for u in syll:
            if u['vowel']:
                break
            n += 1
        return n

    def starts_with_vowel(self, syll):
        return bool(syll) and syll[0]['vowel']

    def final_diphthong_glide(self, syll):
        if not syll:
            return None
        last = syll[-1]
        if last['token'] not in {'j', 'w'}:
            return None
        if not any(u['vowel'] for u in syll[:-1]):
            return None
        return last['token']

    def geminate_glides_between_syllables(self, syllables):
        for i in range(len(syllables) - 1):
            glide = self.final_diphthong_glide(syllables[i])
            if glide and self.starts_with_vowel(syllables[i + 1]):
                syllables[i + 1].insert(0, {'token': glide, 'vowel': False, 'long': False})
                self.note('2.9 glide gemination copied a final diphthongal glide to the following vowel-starting syllable.')
        return syllables

    def is_legal_onset(self, tokens):
        if any(t in self.VOWELS for t in tokens):
            return False
        if len(tokens) == 1:
            return True
        if len(tokens) == 2:
            return tokens in self.LEGAL_ONSETS_2
        if len(tokens) == 3:
            return tokens in self.LEGAL_ONSETS_3
        return False

    def render_syllable(self, syll, *, after_vowel=False):
        rendered = []
        i = 0
        while i < len(syll):
            unit = syll[i]
            tok = unit['token']
            prefix = unit.get('prefix', '')
            intervocalic_onset = after_vowel and i == 0 and len(syll) > 1 and syll[1]['vowel']

            if self.is_conditional_kn_cluster(syll, i) or self.is_initial_n_cluster(syll, i, 'g'):
                first, second = 'κν' if tok == 'k' else 'гн'
                rendered.append(prefix + first)
                rendered.append(syll[1].get('prefix', '') + second)
                i += 2
                continue

            if tok == 'f':
                text = 'ff' if intervocalic_onset else self.map_f_context(syll, i)
            elif tok == 'ɸ':
                self.note("Approximated bilabial fricative 'ɸ' to contextual Neo-CMEPA /f/.")
                text = 'ff' if intervocalic_onset else self.map_f_context(syll, i)
            elif tok in {'l', 'ɫ', 'ʎ', 'ʟ', 'ɭ'}:
                if tok in self.APPROX_CONSONANTS:
                    self.note(self.APPROX_CONSONANTS[tok][1])
                text = 'll' if intervocalic_onset else self.map_l_context(syll, i)
            elif tok == 'j':
                text = self.map_yod_context(syll, i)
            elif tok == 'w':
                text = self.map_w_context(syll, i)
            else:
                text = self.render_unit(unit)
            rendered.append(prefix + text)
            i += 1
        return ''.join(rendered)

    def is_conditional_kn_cluster(self, syll, idx):
        return self.is_initial_n_cluster(syll, idx, 'k')

    def is_initial_n_cluster(self, syll, idx, first):
        return (
            idx == 0 and len(syll) >= 2
            and syll[0]['token'] == first and syll[1]['token'] == 'n'
            and not syll[0].get('vowel') and not syll[1].get('vowel')
        )

    def is_coda_context(self, syll, idx):
        # A consonant is treated as coda when it follows a nucleus and no later
        # nucleus remains inside the same syllable. This covers ordinary
        # syllable-final and word-final codas without applying coda spellings to
        # onset clusters.
        has_vowel_before = any(u['vowel'] for u in syll[:idx])
        has_vowel_after = any(u['vowel'] for u in syll[idx + 1:])
        return has_vowel_before and not has_vowel_after

    def map_f_context(self, syll, idx):
        # 2.9: coda /f/ gets doubled to steer final/coda frication.
        if self.is_coda_context(syll, idx):
            return 'ff'
        return 'f'

    def map_l_context(self, syll, idx):
        # 2.9: assume Middle-English-style dark /l/ in coda position and render
        # it as ll. Explicit IPA /ɫ/ is mapped the same way, but onset /l/ or /ɫ/
        # remains plain l to avoid triggering Spanish-like onset ll behavior.
        if self.is_coda_context(syll, idx):
            return 'll'
        return 'l'

    def map_yod_context(self, syll, idx):
        # Falling diphthongs and explicit coda /j/ get Cyrillic short-i.
        # Onset /j/ and palatalization yods get Latin y in 2.9.
        has_vowel_before = any(u['vowel'] for u in syll[:idx])
        has_vowel_after = any(u['vowel'] for u in syll[idx + 1:])
        if has_vowel_before and not has_vowel_after:
            return 'й'
        return 'y'

    def map_w_context(self, syll, idx):
        # Falling diphthongs and explicit coda /w/ get Cyrillic short-u ў.
        # Onset /w/ stays Latin w.
        has_vowel_before = any(u['vowel'] for u in syll[:idx])
        has_vowel_after = any(u['vowel'] for u in syll[idx + 1:])
        if has_vowel_before and not has_vowel_after:
            return 'ў'
        return 'w'

    def render_unit(self, unit):
        tok = unit['token']
        if unit['vowel']:
            return self.map_vowel(tok, unit['long'])
        return self.map_consonant(tok)

    def map_consonant(self, tok):
        if tok in self.EXACT_CONSONANTS:
            return self.EXACT_CONSONANTS[tok]
        if tok in self.APPROX_CONSONANTS:
            rendered, msg = self.APPROX_CONSONANTS[tok]
            self.note(msg)
            return rendered
        if tok in self.VOWELS:
            return self.map_vowel(tok, False)
        if tok in {'ʘ', 'ǀ', 'ǁ', 'ǂ', 'ǃ'}:
            self.note(f"Click consonant {tok!r} is not represented in Neo-CMEPA; it was marked explicitly.")
            return f'⟦{tok}⟧'
        self.note(f"Unhandled symbol {tok!r} was marked explicitly.")
        return f'⟦{tok}⟧'

    def map_vowel(self, base, long=False):
        """Map IPA vowels into the deliberately small Neo-CMEPA vowel bins.

        Length and quality are selected from the IPA input. Some formerly
        shared spellings split only for the specific vowel under audition.
        """
        if base == 'ə':
            if long:
                self.note("Long schwa was reduced to short schwa 'ը'.")
            return 'ը'

        if base == 'ʌ':
            return 'ă'

        if base in {'ɘ', 'ɜ', 'ɞ'}:
            self.note(f"Approximated central vowel {base!r} to schwa 'ը'.")
            return 'ը'

        if base == 'ɶ':
            self.note("Approximated open front rounded /ɶ/ to the /œ/ bin.")
            base = 'œ'
        if base in {'ø', 'œ'}:
            return 'ő' if long else {'ø': 'ö', 'œ': 'œu'}[base]
        if base in {'y', 'ʏ'}:
            return 'ű' if long else {'y': 'ӳ', 'ʏ': 'ü'}[base]
        if base == 'æ':
            return 'әә' if long else 'ә'

        if base in {'ɤ', 'ɯ'}:
            if long:
                self.note(f"Length on {base!r} shares the short vowel spelling.")
            return 'ơ' if base == 'ɤ' else 'ư'

        if base in {'a', 'ä', 'ɑ', 'ɐ'}:
            if long:
                if base == 'a':
                    return 'áá'
                self.note(f"Used the long open-vowel fallback 'á' for {base!r}.")
                return 'á'
            if base == 'ɐ':
                self.note("Approximated near-open central /ɐ/ to the STRUT spelling ă.")
            return {'a': 'а', 'ä': 'α', 'ɐ': 'ă', 'ɑ': 'ա'}[base]

        if base in {'e', 'ɛ'}:
            if long:
                return 'ȇ' if base == 'e' else 'ɛɛ'
            if base != 'ɛ':
                self.note(f"Approximated vowel {base!r} to Neo-CMEPA short /ɛ/.")
            return 'ɛ'

        if base in {'i', 'ɪ', 'ɨ'}:
            if long:
                if base == 'i':
                    return 'į'
                self.note(f"Used the long close-vowel fallback 'í' for {base!r}.")
                return 'í'
            if base != 'ɪ':
                self.note(f"Approximated vowel {base!r} to Neo-CMEPA short /ɪ/.")
            return 'ɪ'

        if base in {'o', 'ɔ', 'ɵ', 'ɒ'}:
            if long:
                if base in {'ɵ', 'ɒ'}:
                    self.note(f"Used the established long rounded-vowel fallback for {base!r}.")
                return {'o': 'óó', 'ɔ': 'ɔɔ', 'ɵ': 'ó', 'ɒ': 'ò'}[base]
            if base != 'ɔ':
                self.note(f"Approximated vowel {base!r} to Neo-CMEPA short /ɔ/.")
            return 'ɔ'

        if base in {'u', 'ʊ', 'ʉ'}:
            if long:
                if base == 'u':
                    return 'ū'
                self.note(f"Used the long rounded-vowel fallback 'ú' for {base!r}.")
                return 'ú'
            if base == 'u':
                return 'у́'
            if base != 'ʊ':
                self.note(f"Approximated vowel {base!r} to Neo-CMEPA short /ʊ/.")
            return 'ẁ'

        self.note(f"Unhandled vowel {base!r} was marked explicitly.")
        return f'⟦{base}⟧'
