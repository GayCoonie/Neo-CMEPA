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
        expected = "Σwɛt σɔң fαll αll κνịχt гнαt hwėll wɔɔρd ρɛɛd ρɔɔ'tă fả'dăρ θαңk јα αј αў ժα"
        self.assertEqual(self.convert(source), expected)

    def test_sigma_at_syllable_and_word_boundaries(self):
        ipa = '/sa sta as asa as.a a.sa ast sks az za s z/'
        expected = "σα σtα ας α'σα ασ'α α'σα ασt σkς αզ զα ς զ"
        self.assertEqual(self.convert(ipa, capitalize_lines=False), expected)
        self.assertEqual(self.convert(ipa, no_syllabification=True, capitalize_lines=False),
                         "σα σtα ας ασα ασα ασα ασt σkς αզ զα ς զ")
        self.assertEqual(self.convert('sas\nsta\nas'), 'Σας\nΣtα\nας')
        self.assertEqual(self.convert('/as a/', universal_gemination=True), "ασ'σα")

    def test_final_sigma_with_labels_case_punctuation_and_compounds(self):
        text = '[chorus σ]\ns\nss\nsas-stas, (as)! s?\nt͡sa, at͡s!'
        expected = '[chorus σ]\nς\nΣς\nΣας-σtας, (ας)! ς?\nTσα, αtς!'
        for unmarked in (False, True):
            with self.subTest(no_syllabification=unmarked):
                self.assertEqual(self.convert(text, no_syllabification=unmarked), expected)
                self.assertEqual(self.convert('/as,as as…as/', no_syllabification=unmarked),
                                 'ας,ας ας…ας')
                self.assertEqual(self.convert('/ss/', capitalize_lines=False,
                                              no_syllabification=unmarked), 'σς')
        self.assertEqual(self.convert('/as a/', universal_gemination=True,
                                      no_syllabification=True), 'ας α')

    def test_consonant_spellings_keep_affricates_and_voicing_distinct(self):
        self.assertEqual(self.convert('/g ɡ ɣ v av s z ʃ ʒ tʃ dʒ ʍ ɛ/',
                                      capitalize_lines=False),
                         'ґ ґ ɠ վ αվ ς զ ş ժ č џ hw ɛ')

    def test_tied_and_untied_s_components(self):
        self.assertEqual(self.convert('/t͡s t͜s ʦ ts d͡z d͜z ʣ dz/', capitalize_lines=False),
                         'tς tς tς tς dզ dզ dզ dզ')

    def test_fallback_doubling_obeys_alpha_spelling(self):
        # A blocked onset keeps these non-Latin codas single.
        for ipa, medial, final in [('s', 'σ', 'ς'), ('g', 'ґ', 'ґ'), ('ʒ', 'ժ', 'ժ'), ('z', 'զ', 'զ')]:
            with self.subTest(ipa=ipa):
                self.assertEqual(self.convert(f'a{ipa} za', universal_gemination=True,
                                              capitalize_lines=False), f'α{final} զα')
                self.assertEqual(self.convert(f'a{ipa} a', universal_gemination=True,
                                              capitalize_lines=False), f"α{medial}'{medial}α")

    def test_unselected_long_vowels(self):
        self.assertEqual(self.convert('/ɑː äː ɐː ɪː ɨː ɵː ɒː ʊː ʉː/', capitalize_lines=False),
                         'á á á í í ó ò ú ú')

    def test_alpha_three_spellings_in_both_output_modes(self):
        ipa = 't͡ʃ\nt͜ʃ\nʧ\ntʃ\nx\nç\nz\na\naː\neː\nɪ\nɪ̈\ni\nɨ\ny\noː\nu\nuː\nə\nʌ'
        lower = 'č\nč\nč\nč\nχ\nχ\nզ\nα\nả\nė\nị\nị\nị\nị\nү\nũũ\nú\nū\nă\nă'
        upper = 'Č\nČ\nČ\nČ\nΧ\nΧ\nԶ\nα\nẢ\nĖ\nỊ\nỊ\nỊ\nỊ\nҮ\nŨũ\nÚ\nŪ\nĂ\nĂ'
        for unmarked in (False, True):
            for caps, expected in [(False, lower), (True, upper)]:
                with self.subTest(no_syllabification=unmarked, capitalize_lines=caps):
                    self.assertEqual(self.convert(ipa, no_syllabification=unmarked,
                                                  capitalize_lines=caps), expected)

    def test_alpha_three_approximations_share_new_spellings(self):
        ipa = 'χ ħ ʜ ɧ ɮ ɬ̬ d͡z ɘ ɜ ɞ ɚ ɝ n̩ əː'
        self.assertEqual(self.convert(ipa, capitalize_lines=False),
                         'χ χ χ χ զ զ dզ ă ă ă ăr ăr ăn ă')

    def test_alpha_vowel_codepoints(self):
        # Some of these strings look alike in the fonts used by the audit site.
        cases = {
            'u': (0x00FA,), 'y': (0x04AF,), 'ʊ': (0x1E81,), 'ɪ': (0x1ECB,),
            'eː': (0x0117,), 'iː': (0x012F,), 'uː': (0x016B,),
            'aː': (0x1EA3,), 'oː': (0x0169, 0x0169),
            'æː': (0x04D9, 0x04D9), 'ɛː': (0x025B, 0x025B),
            'ɔː': (0x0254, 0x0254), 'œ': (0x0153, 0x0075), 'ə': (0x0103,),
        }
        for ipa, codepoints in cases.items():
            with self.subTest(ipa=ipa):
                output = self.convert(ipa, capitalize_lines=False)
                self.assertEqual(tuple(map(ord, output)), codepoints)

    def test_cli_uses_alpha_spellings(self):
        output = io.StringIO()
        with patch('sys.stdin', io.StringIO('/svus ʍœ ɛː aj r ʁ̞ eː/')), redirect_stdout(output):
            self.assertEqual(main(['--no-capitalize-lines']), 0)
        self.assertEqual(output.getvalue(), 'σվúς hwœu ɛɛ αј ρ р ė')

    def test_contextual_consonants(self):
        self.assertEqual(self.convert("/sa sta as hɔrs/"), "Σα σtα ας hɔρς")
        self.assertEqual(self.convert("/fa af af.a a.fa/"), "Fα αff αff'α α'fα")
        self.assertEqual(self.convert("/la al ɫa aɫ al.a a.la/"), "Lα αll lα αll αll'α α'lα")

    def test_approximants_trills_taps_and_voiced_fricatives(self):
        self.assertEqual(self.convert("v β ɹ ɻ r ɾ ɽ ʀ ʁ ʁ̞", capitalize_lines=False),
                         "վ β r r ρ ρ ρ ρ ρ р")
        self.assertEqual(self.convert("ɹä ɻä är äɻ äɾ", capitalize_lines=False),
                         "rα rα αρ αr αρ")

    def test_rhotic_contrast_in_case_and_context(self):
        self.assertEqual(self.convert('ra\nɾa\nɽa\nɹa\nɻa\nʀa\nʁa'),
                         'Ρα\nΡα\nΡα\nRα\nRα\nΡα\nΡα')
        self.assertEqual(self.convert('/ar aɾ aɽ aɹ aɻ aʀ aʁ/', capitalize_lines=False),
                         'αρ αρ αρ αr αr αρ αρ')
        self.assertEqual(self.convert('/ɚ ɝ əɹ ər/', capitalize_lines=False), 'ăr ăr ăr ăρ')

    def test_retained_contrasts_in_case(self):
        ipa = 'j\nʝ\nr\nɹ\nʁ̞\neː\nɛ\nɛː'
        caps = (0x0408, 0x0408, 0x03A1, 0x0052, 0x0420, 0x0116, 0x0190)
        lower = (0x0458, 0x0458, 0x03C1, 0x0072, 0x0440, 0x0117, 0x025B)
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
                                     'kјα јα αј јα јwα αј')

    def test_trial_vowels_and_positional_glides(self):
        self.assertEqual(self.convert("ɪ̈ e̞ ɤ̟ æ̝ ɐ̠ ä", strict_diphthongs=True),
                         "Ị ɛ ơ ә ă α")
        self.assertEqual(self.convert("ɪ̈ɰ ɐ̠ɰ ɰä äɰ", strict_diphthongs=True),
                         "Ịў ăў wα αў")
        self.assertEqual(self.convert("äj\nɪ̈j\ne̞\næː\nɛː"), "αј\nỊј\nƐ\nӘә\nƐɛ")

    def test_contextual_glides(self):
        self.assertEqual(self.convert("/ja nja aj aɪ ɔɪ ajm/"), "Јα nјα αј αј ɔј αјm")
        self.assertEqual(self.convert("/wa aw aʊ awt ʍa/"), "Wα αў αў αўt hwα")

    def test_initial_clusters_and_undertie(self):
        self.assertEqual(self.convert("/knɪxt gnat/"), "Κνịχt гнαt")
        self.assertEqual(self.convert("/a‿ta/"), "α'tα")

    def test_core_vowel_bins(self):
        for ipa, short, long in [
            ('ø', 'ö', 'ő'), ('œ', 'œu', 'ő'), ('y', 'ү', 'ű'), ('ʏ', 'ü', 'ű'),
            ('ɤ', 'ơ', 'ơ'), ('ɯ', 'ư', 'ư'), ('ʌ', 'ă', 'ă'),
            ('æ', 'ә', 'әә'), ('a', 'α', 'ả'), ('ä', 'α', 'á'), ('ɑ', 'ա', 'á'),
            ('ɐ', 'ă', 'á'), ('ʊ', 'ẁ', 'ú'), ('ʉ', 'ẁ', 'ú'), ('ɛ', 'ɛ', 'ɛɛ'),
            ('e', 'ɛ', 'ė'), ('i', 'ị', 'į'), ('o', 'ɔ', 'ũũ'), ('u', 'ú', 'ū'),
        ]:
            with self.subTest(ipa=ipa):
                self.assertEqual(self.convert(f'/{ipa} {ipa}ː/', capitalize_lines=False),
                                 f'{short} {long}')
        self.assertEqual([ord(ch) for ch in self.convert('/æ a ä ɑ/', capitalize_lines=False)[::2]],
                         [0x04D9, 0x03B1, 0x03B1, 0x0561])

    def test_open_vowel_spelling_survives_normalization(self):
        self.assertEqual(self.convert('/ä ä a̠ ɑ̟ ɑ̈ ɑ a æ/'), 'α α α α α ա α ә')
        self.assertEqual(self.convert('/äj äw ɑj æw ã ä̃/'), 'αј αў աј әў α α')
        self.assertEqual(self.convert('/æ/\n/a/\n/ä/\n/ɑ/\n/ʊ/\n/u/'),
                         'Ә\nα\nα\nԱ\nẀ\nÚ')

    def test_explicit_vowels_and_glides_with_new_short_bins(self):
        self.assertEqual(self.convert('/ä.ʊ ɑ.u æ.ɯ a.ɤ/', strict_diphthongs=True),
                         "α'ẁ ա'ú ә'ư α'ơ")
        self.assertEqual(self.convert('/ä.ʊ ɑ.u æ.ɯ a.ɤ/', strict_diphthongs=True,
                                      no_syllabification=True), 'αẁ աú әư αơ')
        self.assertEqual(self.convert('/äʊ̯ aʊ̯ ɑʊ̯ æʊ̯/'), 'αў αў աў әў')

    def test_remaining_ipa_chart_vowel_fallbacks(self):
        self.assertEqual(self.convert('/ɘ ɘː ɶ ɶː ɒ ɒː œ œː/'), 'Ă ă œu ő ɔ ò œu ő')

    def test_back_unrounded_nuclei_and_glides(self):
        self.assertEqual(self.convert("/ɤ̟d ɯ̽t kʌt ɐ ɑ ɒ/"), "Ơd ưt kăt ă ա ɔ")
        self.assertEqual(self.convert("/ɯj ɤw aɯ̯ ɤ̯a/", strict_diphthongs=True),
                         "Ưј ơў αў wα")

    def test_selected_long_a_quality_uses_hook_above(self):
        self.assertEqual(self.convert("/aː ɑː ɐː ʌː æː ɛː a æ/"), "Ả á á ă әә ɛɛ α ә")
        self.assertEqual(self.convert("/aːɪə/", geminate_diphthong_glides=True), "Ảј'јă")

    def test_voiceless_laterals_are_one_unit(self):
        for lateral in ('ɬ', 'l̥', 'l̊', 'ɫ̥', 'ɭ̊', 'ʎ̥', 'ʟ̥', 'ɺ̥', 'ɮ̥', 'ꞎ', '𝼆', '𝼄', '𝼓'):
            with self.subTest(lateral=lateral):
                output, notes = self.converter.convert_text(
                    f"/{lateral}aː aː{lateral} a{lateral}a/")
                self.assertEqual(output, "Лхả ảлх α'лхα")
                self.assertEqual(notes, [])
                self.assertEqual(self.convert(f"/a{lateral}a/", no_syllabification=True), "αлхα")
                self.assertEqual(self.convert(f"/a{lateral}.a a{lateral}.pa/", universal_gemination=True),
                                 "αлх'лхα αлх'pα")
        self.assertEqual(self.convert("/l ɫ aɫ ɮ ɬ̬ l̥ʷa l̥̩/"), "L l αll զ զ лхwα ăлх")

    def test_fricatives(self):
        for universal in (True, False):
            output, notes = self.converter.convert_text('/aɣ ta aç ta ax/',
                universal_gemination=universal, capitalize_lines=False)
            self.assertEqual(output, 'αɠ tα αχ tα αχ')
            self.assertEqual(notes, [])

    def test_gn_position_and_prefixes(self):
        self.assertEqual(self.convert('/ɡna a.gna agna ag.na agn ga na/'),
                         "Гнα α'гнα αґ'nα αґ'nα αґn ґα nα")
        syll = [{'token': 'g', 'vowel': False, 'prefix': '1'},
                {'token': 'n', 'vowel': False, 'prefix': '2'}]
        self.assertEqual(self.converter.render_syllable(syll), '1г2н')

    def test_closing_offglides_stay_with_the_nucleus(self):
        for ipa, nucleus, glide, onset in [
            ('aɪə', 'α', 'ј', 'ј'), ('aɪ̯ə', 'α', 'ј', 'ј'),
            ('aʊə', 'α', 'ў', 'w'), ('aʊ̯ə', 'α', 'ў', 'w'),
            ('aːɪə', 'ả', 'ј', 'ј'), ('œːʉə', 'ő', 'ў', 'w'),
            ('æʏə', 'ә', 'ј', 'ј'), ('aø̯ə', 'α', 'ј', 'ј'),
            ('aȋə', 'α', 'ј', 'ј'),
        ]:
            for resyllabify in (False, True):
                for copy in (False, True):
                    for universal in (False, True):
                        with self.subTest(ipa=ipa, resyllabify=resyllabify,
                                          copy=copy, universal=universal):
                            self.assertEqual(self.convert(
                                ipa, capitalize_lines=False, resyllabify_output=resyllabify,
                                geminate_diphthong_glides=copy, universal_gemination=universal,
                            ), nucleus + glide + "'" + (onset if copy else '') + 'ă')

    def test_offglides_and_explicit_boundaries(self):
        self.assertEqual(self.convert('/a.i a.jə a.wə a.i̯ə a.u̯ə ajə awə/'),
                         "α'ị α'јă α'wă α'јă α'wă α'јă α'wă")
        self.assertEqual(self.convert('/pa.aɪə aʊə.ta aɪtə aɪstra/'),
                         "Pα'αј'ă αў'ă'tα αј'tă αј'σtρα")
        self.assertEqual(self.convert('/aɪə-aʊə/', geminate_diphthong_glides=True),
                         "αј'јă-αў'wă")
        self.assertEqual(self.convert('/aɪ ə, aʊ. ə/', geminate_diphthong_glides=True),
                         "αј'јă, αў. ă")

    def test_optional_repairs_are_off_by_default(self):
        self.assertEqual(self.convert("/a pa/"), "α pα")
        self.assertEqual(self.convert("/aj a/"), "αј α")
        self.assertEqual(self.convert("/ak a/"), "αk α")

    def test_resyllabification(self):
        self.assertEqual(
            self.convert("/a pa/", resyllabify_output=True),
            "αp'α",
        )

    def test_diphthong_glide_gemination(self):
        self.assertEqual(
            self.convert("/aj a/", geminate_diphthong_glides=True),
            "αј'јα",
        )

    def test_universal_gemination_and_fallback(self):
        self.assertEqual(
            self.convert("/ak a/", universal_gemination=True),
            "αk'kα",
        )
        self.assertEqual(
            self.convert("/ak ta/", universal_gemination=True),
            "αck tα",
        )

    def test_intervocalic_glide_copy_precedes_onset_assignment(self):
        for resyllabify in (False, True):
            self.assertEqual(self.convert(
                "/eje ewe e.je e.we ej.e ew.e eɪ̯e ejje adjɛ agwɔd/",
                geminate_diphthong_glides=True, resyllabify_output=resyllabify,
            ), "Ɛј'јɛ ɛў'wɛ ɛ'јɛ ɛ'wɛ ɛј'јɛ ɛў'wɛ ɛј'јɛ ɛј'јɛ αd'јɛ "
               + ("αґ'wɔd" if resyllabify else "α'ґwɔd"))

    def test_strict_vowels_and_explicit_glides(self):
        self.assertEqual(self.convert(
            "/diuf di.uf djuf di̯uf diwf diu̯f aːiu ə.aei u̯ɔd aȋə/",
            strict_diphthongs=True, capitalize_lines=False,
        ), "dị'úff dị'úff dјúff dјúff dịўff dịўff ả'ị'ú ă'α'ɛ'ị wɔd αј'ă")
        self.assertEqual(self.convert("/diuf/"), "Dịўff")
        self.assertEqual(self.convert("/aɪ̯ə-eje/", strict_diphthongs=True,
                                     geminate_diphthong_glides=True), "αј'јă-ɛј'јɛ")

    def test_unmarked_output_ignores_boundaries_before_repair(self):
        for mark in ('.', '·', '|'):
            with self.subTest(mark=mark):
                self.assertEqual(self.convert(f'/di{mark}uf a{mark}jə/',
                    no_syllabification=True, geminate_diphthong_glides=True), "Dịўff αјјă")
                self.assertEqual(self.convert(f'/di{mark}uf/',
                    strict_diphthongs=True, no_syllabification=True), "Dịúff")

    def test_unmarked_output_preserves_whitespace_and_blocks_extra_copies(self):
        self.assertEqual(self.convert(
            "  /aj/  \t/a/  /ak/ /a/\r\n/aw/\n\n/a/ /aw/, /a/ /ap.ta/-/ewe/  ",
            no_syllabification=True, resyllabify_output=True, universal_gemination=True,
            geminate_diphthong_glides=True, capitalize_lines=False,
        ), "  αј  \tјα  αk α\r\nαў\n\nα αў, α αptα-ɛўwɛ  ")
        self.assertEqual(self.convert("/aɪtə aɪə eje/", no_syllabification=True),
                         "αјtă αјă ɛјɛ")

    def test_unmarked_output_preserves_phoneme_spellings(self):
        text = "/af al afa ala af.a a.la fa la afla aɸa aɫa ap ata at.ta/"
        expected = "αff αll αffα αllα αffα αllα fα lα αflα αffα αllα αp αtα αttα"
        for universal in (False, True):
            self.assertEqual(self.convert(text, no_syllabification=True,
                                          universal_gemination=universal), expected)
        self.assertEqual(self.convert("/afa ala/"), "α'fα α'lα")

    def test_suno_tags_are_verbatim_with_all_structural_options(self):
        tag = "  [verse 1: cafe\u0301 🎵]\t\r\n"
        source = tag + "eje\r\n\r\ndiuf\r\n[chorus]"
        text, notes = self.converter.convert_text(source, strict_diphthongs=True,
            no_syllabification=True, geminate_diphthong_glides=True,
            universal_gemination=True, resyllabify_output=True)
        self.assertEqual(text, tag + "Ɛјјɛ\r\n\r\nDịúff\r\n[chorus]")
        self.assertFalse(any("🎵" in note for note in notes))

    def test_bracket_majority_counts_nonblank_lines_across_the_song(self):
        source = "[aɪ]\n\n  \n[ewe]\na\n"
        self.assertEqual(self.convert(source), "αј\n\n  \nƐ'wɛ\nα\n")
        self.assertEqual(self.convert("[aɪ]"), "αј")
        self.assertEqual(self.convert("[verse]\na"), "[verse]\nα")
        self.assertEqual(self.convert("[verse]\na\na"), "[verse]\nα\nα")
        self.assertEqual(self.convert(" \n\t"), " \n\t")

    def test_only_wholly_bracketed_lines_bypass_conversion(self):
        self.assertEqual(self.convert("[a] a [a]\n[verse]\na"),
                         "α α α\n[verse]\nα")
        self.assertEqual(self.convert("[quiet [echo]] [repeat]\na"),
                         "[quiet [echo]] [repeat]\nα")

    def test_notes_reset_between_calls(self):
        _, first_notes = self.converter.convert_text("/aɪ/")
        _, second_notes = self.converter.convert_text("/a/")
        self.assertTrue(first_notes)
        self.assertEqual(second_notes, [])


if __name__ == "__main__":
    unittest.main()
