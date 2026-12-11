import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from neo_cmepa import NeoCMEPAConverter
from neo_cmepa.cli import main


class ConverterTests(unittest.TestCase):
    def setUp(self):
        self.converter = NeoCMEPAConverter()

    def convert(self, text, **options):
        converted, _ = self.converter.convert_text(text, **options)
        return converted

    def test_readme_example_matches_converter(self):
        source = "/swɛt sɔŋ fal al knixt gnat ʍeːl wɔːrd rɛːd rɔːtə faːdər θaŋk ja aɪ aʊ ʒa/"
        expected = "Σwɛt σɔң fаll аll κνɪkht гнаt hwéll wɔɔρd ρɛɛd ρɔɔ'tը fáá'dըρ θаңk ја ај аў ժа"
        self.assertEqual(self.convert(source), expected)

    def test_sigma_at_syllable_and_word_boundaries(self):
        ipa = '/sa sta as asa as.a a.sa ast sks az za s z/'
        expected = "σа σtа аς а'σа аσ'а а'σа аσt σkς аz zа ς z"
        self.assertEqual(self.convert(ipa, capitalize_lines=False), expected)
        self.assertEqual(self.convert(ipa, no_syllabification=True, capitalize_lines=False),
                         "σа σtа аς аσа аσа аσа аσt σkς аz zа ς z")
        self.assertEqual(self.convert('sas\nsta\nas'), 'Σаς\nΣtа\nАς')
        self.assertEqual(self.convert('/as a/', universal_gemination=True), "Аσ'σа")

    def test_final_sigma_with_labels_case_punctuation_and_compounds(self):
        text = '[chorus σ]\ns\nss\nsas-stas, (as)! s?\nt͡sa, at͡s!'
        expected = '[chorus σ]\nς\nΣς\nΣаς-σtаς, (аς)! ς?\nTσа, аtς!'
        for unmarked in (False, True):
            with self.subTest(no_syllabification=unmarked):
                self.assertEqual(self.convert(text, no_syllabification=unmarked), expected)
                self.assertEqual(self.convert('/as,as as…as/', no_syllabification=unmarked),
                                 'Аς,аς аς…аς')
                self.assertEqual(self.convert('/ss/', capitalize_lines=False,
                                              no_syllabification=unmarked), 'σς')
        self.assertEqual(self.convert('/as a/', universal_gemination=True,
                                      no_syllabification=True), 'Аς а')

    def test_consonant_spellings_keep_affricates_and_voicing_distinct(self):
        self.assertEqual(self.convert('/g ɡ ɣ v av s z ʃ ʒ tʃ dʒ ʍ ɛ/',
                                      capitalize_lines=False),
                         'ґ ґ ɠ վ аվ ς z ş ժ ч џ hw ɛ')

    def test_tied_and_untied_s_components(self):
        self.assertEqual(self.convert('/t͡s t͜s ʦ ts d͡z d͜z ʣ dz/', capitalize_lines=False),
                         'tς tς tς tς dz dz dz dz')

    def test_fallback_doubling_obeys_alpha_spelling(self):
        # A blocked onset keeps these non-Latin codas single.
        for ipa, medial, final in [('s', 'σ', 'ς'), ('g', 'ґ', 'ґ'), ('ʒ', 'ժ', 'ժ')]:
            with self.subTest(ipa=ipa):
                self.assertEqual(self.convert(f'a{ipa} za', universal_gemination=True,
                                              capitalize_lines=False), f'а{final} zа')
                self.assertEqual(self.convert(f'a{ipa} a', universal_gemination=True,
                                              capitalize_lines=False), f"а{medial}'{medial}а")

    def test_unselected_long_vowels(self):
        self.assertEqual(self.convert('/ɑː äː ɐː ɪː ɨː ɵː ɒː ʊː ʉː/', capitalize_lines=False),
                         'á á á í í ó ò ú ú')

    def test_alpha_vowel_codepoints(self):
        # Some of these strings look alike in the fonts used by the audit site.
        cases = {
            'u': (0x0443, 0x0301), 'y': (0x04F3,), 'ʊ': (0x1E81,),
            'eː': (0x00E9,), 'iː': (0x012F,), 'uː': (0x016B,),
            'aː': (0x00E1, 0x00E1), 'oː': (0x00F3, 0x00F3),
            'æː': (0x04D9, 0x04D9), 'ɛː': (0x025B, 0x025B),
            'ɔː': (0x0254, 0x0254), 'œ': (0x0153, 0x0075), 'ə': (0x0568,),
        }
        for ipa, codepoints in cases.items():
            with self.subTest(ipa=ipa):
                output = self.convert(ipa, capitalize_lines=False)
                self.assertEqual(tuple(map(ord, output)), codepoints)

    def test_cli_uses_alpha_spellings(self):
        output = io.StringIO()
        with patch('sys.stdin', io.StringIO('/svus ʍœ ɛː aj r ʁ̞ eː/')), redirect_stdout(output):
            self.assertEqual(main(['--no-capitalize-lines']), 0)
        self.assertEqual(output.getvalue(), 'σվу́ς hwœu ɛɛ ај ρ р é')

    def test_contextual_consonants(self):
        self.assertEqual(self.convert("/sa sta as hɔrs/"), "Σа σtа аς hɔρς")
        self.assertEqual(self.convert("/fa af af.a a.fa/"), "Fа аff аff'а а'fа")
        self.assertEqual(self.convert("/la al ɫa aɫ al.a a.la/"), "Lа аll lа аll аll'а а'lа")

    def test_approximants_trills_taps_and_voiced_fricatives(self):
        self.assertEqual(self.convert("v β ɹ ɻ r ɾ ɽ ʀ ʁ ʁ̞", capitalize_lines=False),
                         "վ β r r ρ ρ ρ ρ ρ р")
        self.assertEqual(self.convert("ɹä ɻä är äɻ äɾ", capitalize_lines=False),
                         "rα rα αρ αr αρ")

    def test_rhotic_contrast_in_case_and_context(self):
        self.assertEqual(self.convert('ra\nɾa\nɽa\nɹa\nɻa\nʀa\nʁa'),
                         'Ρа\nΡа\nΡа\nRа\nRа\nΡа\nΡа')
        self.assertEqual(self.convert('/ar aɾ aɽ aɹ aɻ aʀ aʁ/', capitalize_lines=False),
                         'аρ аρ аρ аr аr аρ аρ')
        self.assertEqual(self.convert('/ɚ ɝ əɹ ər/', capitalize_lines=False), 'ըr ըr ըr ըρ')

    def test_alpha2_unicode_and_case(self):
        ipa = 'j\nʝ\nr\nɹ\nʁ̞\neː\nɛ\nɛː'
        caps = (0x0408, 0x0408, 0x03A1, 0x0052, 0x0420, 0x00C9, 0x0190)
        lower = (0x0458, 0x0458, 0x03C1, 0x0072, 0x0440, 0x00E9, 0x025B)
        for capitalize, expected in [(True, caps), (False, lower)]:
            with self.subTest(capitalize=capitalize):
                lines = self.convert(ipa, capitalize_lines=capitalize).splitlines()
                self.assertEqual(tuple(map(ord, lines[:-1])), expected)
                self.assertEqual(tuple(map(ord, lines[-1])), (expected[-1], 0x025B))

    def test_palatalization_and_approximations_use_cyrillic_je(self):
        for unmarked in (False, True):
            for strict in (False, True):
                with self.subTest(no_syllabification=unmarked, strict_diphthongs=strict):
                    self.assertEqual(self.convert('/kʲa ʝa aʝ i̯a ɥa aj/',
                                                  no_syllabification=unmarked,
                                                  strict_diphthongs=strict,
                                                  capitalize_lines=False),
                                     'kја ја ај ја јwа ај')

    def test_trial_vowels_and_positional_glides(self):
        self.assertEqual(self.convert("ɪ̈ e̞ ɤ̟ æ̝ ɐ̠ ä", strict_diphthongs=True),
                         "ɪ ɛ ơ ә ă α")
        self.assertEqual(self.convert("ɪ̈ɰ ɐ̠ɰ ɰä äɰ", strict_diphthongs=True),
                         "ɪў ăў wα αў")
        self.assertEqual(self.convert("äj\nɪ̈j\ne̞\næː\nɛː"), "αј\nɪј\nƐ\nӘә\nƐɛ")

    def test_contextual_glides(self):
        self.assertEqual(self.convert("/ja nja aj aɪ ɔɪ ajm/"), "Ја nја ај ај ɔј ајm")
        self.assertEqual(self.convert("/wa aw aʊ awt ʍa/"), "Wа аў аў аўt hwа")

    def test_initial_clusters_and_undertie(self):
        self.assertEqual(self.convert("/knɪxt gnat/"), "Κνɪkht гнаt")
        self.assertEqual(self.convert("/a‿ta/"), "А'tа")

    def test_core_vowel_bins(self):
        for ipa, short, long in [
            ('ø', 'ö', 'ő'), ('œ', 'œu', 'ő'), ('y', 'ӳ', 'ű'), ('ʏ', 'ü', 'ű'),
            ('ɤ', 'ơ', 'ơ'), ('ɯ', 'ư', 'ư'), ('ʌ', 'ă', 'ă'),
            ('æ', 'ә', 'әә'), ('a', 'а', 'áá'), ('ä', 'α', 'á'), ('ɑ', 'ա', 'á'),
            ('ɐ', 'ă', 'á'), ('ʊ', 'ẁ', 'ú'), ('ʉ', 'ẁ', 'ú'), ('ɛ', 'ɛ', 'ɛɛ'),
            ('e', 'ɛ', 'é'), ('i', 'ɪ', 'į'), ('o', 'ɔ', 'óó'), ('u', 'у́', 'ū'),
        ]:
            with self.subTest(ipa=ipa):
                self.assertEqual(self.convert(f'/{ipa} {ipa}ː/', capitalize_lines=False),
                                 f'{short} {long}')
        self.assertEqual([ord(ch) for ch in self.convert('/æ a ä ɑ/', capitalize_lines=False)[::2]],
                         [0x04D9, 0x0430, 0x03B1, 0x0561])

    def test_open_vowel_spelling_survives_normalization(self):
        self.assertEqual(self.convert('/ä ä a̠ ɑ̟ ɑ̈ ɑ a æ/'), 'α α α α α ա а ә')
        self.assertEqual(self.convert('/äj äw ɑj æw ã ä̃/'), 'αј αў աј әў а α')
        self.assertEqual(self.convert('/æ/\n/a/\n/ä/\n/ɑ/\n/ʊ/\n/u/'),
                         'Ә\nА\nα\nԱ\nẀ\nУ́')

    def test_explicit_vowels_and_glides_with_new_short_bins(self):
        self.assertEqual(self.convert('/ä.ʊ ɑ.u æ.ɯ a.ɤ/', strict_diphthongs=True),
                         "α'ẁ ա'у́ ә'ư а'ơ")
        self.assertEqual(self.convert('/ä.ʊ ɑ.u æ.ɯ a.ɤ/', strict_diphthongs=True,
                                      no_syllabification=True), 'αẁ աу́ әư аơ')
        self.assertEqual(self.convert('/äʊ̯ aʊ̯ ɑʊ̯ æʊ̯/'), 'αў аў աў әў')

    def test_remaining_ipa_chart_vowel_fallbacks(self):
        self.assertEqual(self.convert('/ɘ ɘː ɶ ɶː ɒ ɒː œ œː/'), 'Ը ը œu ő ɔ ò œu ő')

    def test_back_unrounded_nuclei_and_glides(self):
        self.assertEqual(self.convert("/ɤ̟d ɯ̽t kʌt ɐ ɑ ɒ/"), "Ơd ưt kăt ă ա ɔ")
        self.assertEqual(self.convert("/ɯj ɤw aɯ̯ ɤ̯a/", strict_diphthongs=True),
                         "Ưј ơў аў wа")

    def test_selected_long_a_quality_uses_doubled_acute(self):
        self.assertEqual(self.convert("/aː ɑː ɐː ʌː æː ɛː a æ/"), "Áá á á ă әә ɛɛ а ә")
        self.assertEqual(self.convert("/aːɪə/", geminate_diphthong_glides=True), "Ááј'јը")

    def test_voiceless_laterals_are_one_unit(self):
        for lateral in ('ɬ', 'l̥', 'l̊', 'ɫ̥', 'ɭ̊', 'ʎ̥', 'ʟ̥', 'ɺ̥', 'ɮ̥', 'ꞎ', '𝼆', '𝼄', '𝼓'):
            with self.subTest(lateral=lateral):
                output, notes = self.converter.convert_text(
                    f"/{lateral}aː aː{lateral} a{lateral}a/")
                self.assertEqual(output, "Лхáá ááлх а'лха")
                self.assertEqual(notes, [])
                self.assertEqual(self.convert(f"/a{lateral}a/", no_syllabification=True), "Алха")
                self.assertEqual(self.convert(f"/a{lateral}.a a{lateral}.pa/", universal_gemination=True),
                                 "Алх'лха алх'pа")
        self.assertEqual(self.convert("/l ɫ aɫ ɮ ɬ̬ l̥ʷa l̥̩/"), "L l аll z z лхwа ըлх")

    def test_fricatives(self):
        for universal in (True, False):
            output, notes = self.converter.convert_text('/aɣ ta aç ta ax/',
                universal_gemination=universal, capitalize_lines=False)
            self.assertEqual(output, 'аɠ tа аχ tа аkh')
            self.assertEqual(notes, [])

    def test_gn_position_and_prefixes(self):
        self.assertEqual(self.convert('/ɡna a.gna agna ag.na agn ga na/'),
                         "Гна а'гна аґ'nа аґ'nа аґn ґа nа")
        syll = [{'token': 'g', 'vowel': False, 'prefix': '1'},
                {'token': 'n', 'vowel': False, 'prefix': '2'}]
        self.assertEqual(self.converter.render_syllable(syll), '1г2н')

    def test_closing_offglides_stay_with_the_nucleus(self):
        for ipa, nucleus, glide, onset in [
            ('aɪə', 'а', 'ј', 'ј'), ('aɪ̯ə', 'а', 'ј', 'ј'),
            ('aʊə', 'а', 'ў', 'w'), ('aʊ̯ə', 'а', 'ў', 'w'),
            ('aːɪə', 'áá', 'ј', 'ј'), ('œːʉə', 'ő', 'ў', 'w'),
            ('æʏə', 'ә', 'ј', 'ј'), ('aø̯ə', 'а', 'ј', 'ј'),
            ('aȋə', 'а', 'ј', 'ј'),
        ]:
            for resyllabify in (False, True):
                for copy in (False, True):
                    for universal in (False, True):
                        with self.subTest(ipa=ipa, resyllabify=resyllabify,
                                          copy=copy, universal=universal):
                            self.assertEqual(self.convert(
                                ipa, capitalize_lines=False, resyllabify_output=resyllabify,
                                geminate_diphthong_glides=copy, universal_gemination=universal,
                            ), nucleus + glide + "'" + (onset if copy else '') + 'ը')

    def test_offglides_and_explicit_boundaries(self):
        self.assertEqual(self.convert('/a.i a.jə a.wə a.i̯ə a.u̯ə ajə awə/'),
                         "А'ɪ а'јը а'wը а'јը а'wը а'јը а'wը")
        self.assertEqual(self.convert('/pa.aɪə aʊə.ta aɪtə aɪstra/'),
                         "Pа'ај'ը аў'ը'tа ај'tը ај'σtρа")
        self.assertEqual(self.convert('/aɪə-aʊə/', geminate_diphthong_glides=True),
                         "Ај'јը-аў'wը")
        self.assertEqual(self.convert('/aɪ ə, aʊ. ə/', geminate_diphthong_glides=True),
                         "Ај'јը, аў. ը")

    def test_optional_repairs_are_off_by_default(self):
        self.assertEqual(self.convert("/a pa/"), "А pа")
        self.assertEqual(self.convert("/aj a/"), "Ај а")
        self.assertEqual(self.convert("/ak a/"), "Аk а")

    def test_resyllabification(self):
        self.assertEqual(
            self.convert("/a pa/", resyllabify_output=True),
            "Аp'а",
        )

    def test_diphthong_glide_gemination(self):
        self.assertEqual(
            self.convert("/aj a/", geminate_diphthong_glides=True),
            "Ај'ја",
        )

    def test_universal_gemination_and_fallback(self):
        self.assertEqual(
            self.convert("/ak a/", universal_gemination=True),
            "Аk'kа",
        )
        self.assertEqual(
            self.convert("/ak ta/", universal_gemination=True),
            "Аck tа",
        )

    def test_intervocalic_glide_copy_precedes_onset_assignment(self):
        for resyllabify in (False, True):
            self.assertEqual(self.convert(
                "/eje ewe e.je e.we ej.e ew.e eɪ̯e ejje adjɛ agwɔd/",
                geminate_diphthong_glides=True, resyllabify_output=resyllabify,
            ), "Ɛј'јɛ ɛў'wɛ ɛ'јɛ ɛ'wɛ ɛј'јɛ ɛў'wɛ ɛј'јɛ ɛј'јɛ аd'јɛ "
               + ("аґ'wɔd" if resyllabify else "а'ґwɔd"))

    def test_strict_vowels_and_explicit_glides(self):
        self.assertEqual(self.convert(
            "/diuf di.uf djuf di̯uf diwf diu̯f aːiu ə.aei u̯ɔd aȋə/",
            strict_diphthongs=True, capitalize_lines=False,
        ), "dɪ'у́ff dɪ'у́ff dју́ff dју́ff dɪўff dɪўff áá'ɪ'у́ ը'а'ɛ'ɪ wɔd ај'ը")
        self.assertEqual(self.convert("/diuf/"), "Dɪўff")
        self.assertEqual(self.convert("/aɪ̯ə-eje/", strict_diphthongs=True,
                                     geminate_diphthong_glides=True), "Ај'јը-ɛј'јɛ")

    def test_unmarked_output_ignores_boundaries_before_repair(self):
        for mark in ('.', '·', '|'):
            with self.subTest(mark=mark):
                self.assertEqual(self.convert(f'/di{mark}uf a{mark}jə/',
                    no_syllabification=True, geminate_diphthong_glides=True), "Dɪўff ајјը")
                self.assertEqual(self.convert(f'/di{mark}uf/',
                    strict_diphthongs=True, no_syllabification=True), "Dɪу́ff")

    def test_unmarked_output_preserves_whitespace_and_blocks_extra_copies(self):
        self.assertEqual(self.convert(
            "  /aj/  \t/a/  /ak/ /a/\r\n/aw/\n\n/a/ /aw/, /a/ /ap.ta/-/ewe/  ",
            no_syllabification=True, resyllabify_output=True, universal_gemination=True,
            geminate_diphthong_glides=True, capitalize_lines=False,
        ), "  ај  \tја  аk а\r\nаў\n\nа аў, а аptа-ɛўwɛ  ")
        self.assertEqual(self.convert("/aɪtə aɪə eje/", no_syllabification=True),
                         "Ајtը ајը ɛјɛ")

    def test_unmarked_output_preserves_phoneme_spellings(self):
        text = "/af al afa ala af.a a.la fa la afla aɸa aɫa ap ata at.ta/"
        expected = "Аff аll аffа аllа аffа аllа fа lа аflа аffа аllа аp аtа аttа"
        for universal in (False, True):
            self.assertEqual(self.convert(text, no_syllabification=True,
                                          universal_gemination=universal), expected)
        self.assertEqual(self.convert("/afa ala/"), "А'fа а'lа")

    def test_suno_tags_are_verbatim_with_all_structural_options(self):
        tag = "  [verse 1: cafe\u0301 🎵]\t\r\n"
        source = tag + "eje\r\n\r\ndiuf\r\n[chorus]"
        text, notes = self.converter.convert_text(source, strict_diphthongs=True,
            no_syllabification=True, geminate_diphthong_glides=True,
            universal_gemination=True, resyllabify_output=True)
        self.assertEqual(text, tag + "Ɛјјɛ\r\n\r\nDɪу́ff\r\n[chorus]")
        self.assertFalse(any("🎵" in note for note in notes))

    def test_bracket_majority_counts_nonblank_lines_across_the_song(self):
        source = "[aɪ]\n\n  \n[ewe]\na\n"
        self.assertEqual(self.convert(source), "Ај\n\n  \nƐ'wɛ\nА\n")
        self.assertEqual(self.convert("[aɪ]"), "Ај")
        self.assertEqual(self.convert("[verse]\na"), "[verse]\nА")
        self.assertEqual(self.convert("[verse]\na\na"), "[verse]\nА\nА")
        self.assertEqual(self.convert(" \n\t"), " \n\t")

    def test_only_wholly_bracketed_lines_bypass_conversion(self):
        self.assertEqual(self.convert("[a] a [a]\n[verse]\na"),
                         "А а а\n[verse]\nА")
        self.assertEqual(self.convert("[quiet [echo]] [repeat]\na"),
                         "[quiet [echo]] [repeat]\nА")

    def test_notes_reset_between_calls(self):
        _, first_notes = self.converter.convert_text("/aɪ/")
        _, second_notes = self.converter.convert_text("/a/")
        self.assertTrue(first_notes)
        self.assertEqual(second_notes, [])


if __name__ == "__main__":
    unittest.main()
