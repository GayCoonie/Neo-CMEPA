import unittest

from neo_cmepa import NeoCMEPAConverter


class ConverterTests(unittest.TestCase):
    def setUp(self):
        self.converter = NeoCMEPAConverter()

    def convert(self, text, **options):
        converted, _ = self.converter.convert_text(text, **options)
        return converted

    def test_readme_example_matches_converter(self):
        source = "/swɛt sɔŋ fal al knixt gnat ʍeːl wɔːrd rɛːd rɔːtə faːdər θaŋk ja aɪ aʊ ʒa/"
        expected = "Сwɛt σɔң fаll аll κνɪkht гнаt hwéll wòрd рαιd рò'tă fá'dăр θаңk yа ай аў žа"
        self.assertEqual(self.convert(source), expected)

    def test_contextual_consonants(self):
        self.assertEqual(self.convert("/sa sta as hɔrs/"), "Σа сtа аß hɔрß")
        self.assertEqual(self.convert("/fa af af.a a.fa/"), "Fа аff аff'а а'fа")
        self.assertEqual(self.convert("/la al ɫa aɫ al.a a.la/"), "Lа аll lа аll аll'а а'lа")

    def test_approximants_trills_taps_and_voiced_fricatives(self):
        self.assertEqual(self.convert("v β ɹ ɻ r ɾ ɽ ʀ ʁ ʁ̞", capitalize_lines=False),
                         "v β r r р р р р р р")
        self.assertEqual(self.convert("ɹä ɻä är äɻ äɾ", capitalize_lines=False),
                         "rα rα αр αr αр")

    def test_trial_vowels_and_positional_glides(self):
        self.assertEqual(self.convert("ɪ̈ e̞ ɤ̟ æ̝ ɐ̠ ä", strict_diphthongs=True),
                         "ɪ ɛ ơ ә ă α")
        self.assertEqual(self.convert("ɪ̈ɰ ɐ̠ɰ ɰä äɰ", strict_diphthongs=True),
                         "ɪў ăў wα αў")
        self.assertEqual(self.convert("äj\nɪ̈j\ne̞\næː\nɛː"), "αй\nɪй\nɛ\nΑι\nΑι")

    def test_contextual_glides(self):
        self.assertEqual(self.convert("/ja nja aj aɪ ɔɪ ajm/"), "Yа nyа ай ай ɔй айm")
        self.assertEqual(self.convert("/wa aw aʊ awt ʍa/"), "Wа аў аў аўt hwа")

    def test_initial_clusters_and_undertie(self):
        self.assertEqual(self.convert("/knɪxt gnat/"), "Κνɪkht гнаt")
        self.assertEqual(self.convert("/a‿ta/"), "А'tа")

    def test_core_vowel_bins(self):
        for ipa, short, long in [
            ('ø', 'ö', 'ő'), ('œ', 'ö', 'ő'), ('y', 'ü', 'ű'), ('ʏ', 'ü', 'ű'),
            ('ɤ', 'ơ', 'ơ'), ('ɯ', 'ư', 'ư'), ('ʌ', 'ă', 'ă'),
            ('æ', 'ә', 'αι'), ('a', 'а', 'á'), ('ä', 'α', 'á'), ('ɑ', 'ա', 'á'),
            ('ɐ', 'ă', 'á'), ('ʊ', 'ұ', 'ú'), ('ʉ', 'ұ', 'ú'), ('ɛ', 'ɛ', 'αι'),
            ('e', 'ɛ', 'é'), ('i', 'ɪ', 'í'), ('o', 'ɔ', 'ó'), ('u', 'у', 'ú'),
        ]:
            with self.subTest(ipa=ipa):
                self.assertEqual(self.convert(f'/{ipa} {ipa}ː/', capitalize_lines=False),
                                 f'{short} {long}')
        self.assertEqual([ord(ch) for ch in self.convert('/æ a ä ɑ/', capitalize_lines=False)[::2]],
                         [0x04D9, 0x0430, 0x03B1, 0x0561])

    def test_open_vowel_spelling_survives_normalization(self):
        self.assertEqual(self.convert('/ä ä a̠ ɑ̟ ɑ̈ ɑ a æ/'), 'α α α α α ա а ә')
        self.assertEqual(self.convert('/äj äw ɑj æw ã ä̃/'), 'αй αў աй әў а α')
        self.assertEqual(self.convert('/æ/\n/a/\n/ä/\n/ɑ/\n/ʊ/\n/u/'),
                         'Ә\nА\nα\nԱ\nҰ\nУ')

    def test_explicit_vowels_and_glides_with_new_short_bins(self):
        self.assertEqual(self.convert('/ä.ʊ ɑ.u æ.ɯ a.ɤ/', strict_diphthongs=True),
                         "α'ұ ա'у ә'ư а'ơ")
        self.assertEqual(self.convert('/ä.ʊ ɑ.u æ.ɯ a.ɤ/', strict_diphthongs=True,
                                      no_syllabification=True), 'αұ աу әư аơ')
        self.assertEqual(self.convert('/äʊ̯ aʊ̯ ɑʊ̯ æʊ̯/'), 'αў аў աў әў')

    def test_remaining_ipa_chart_vowel_fallbacks(self):
        self.assertEqual(self.convert('/ɘ ɘː ɶ ɶː ɒ ɒː œ œː/'), 'Ă ă ö ő ɔ ò ö ő')

    def test_back_unrounded_nuclei_and_glides(self):
        self.assertEqual(self.convert("/ɤ̟d ɯ̽t kʌt ɐ ɑ ɒ/"), "Ơd ưt kăt ă ա ɔ")
        self.assertEqual(self.convert("/ɯj ɤw aɯ̯ ɤ̯a/", strict_diphthongs=True),
                         "Ưй ơў аў wа")

    def test_long_a_uses_acute_across_the_open_a_bin(self):
        self.assertEqual(self.convert("/aː ɑː ɐː ʌː æː ɛː a æ/"), "Á á á ă αι αι а ә")
        self.assertEqual(self.convert("/aːɪə/", geminate_diphthong_glides=True), "Áй'yă")

    def test_voiceless_laterals_are_one_unit(self):
        for lateral in ('ɬ', 'l̥', 'l̊', 'ɫ̥', 'ɭ̊', 'ʎ̥', 'ʟ̥', 'ɺ̥', 'ɮ̥', 'ꞎ', '𝼆', '𝼄', '𝼓'):
            with self.subTest(lateral=lateral):
                output, notes = self.converter.convert_text(
                    f"/{lateral}aː aː{lateral} a{lateral}a/")
                self.assertEqual(output, "Лхá áлх а'лха")
                self.assertEqual(notes, [])
                self.assertEqual(self.convert(f"/a{lateral}a/", no_syllabification=True), "Алха")
                self.assertEqual(self.convert(f"/a{lateral}.a a{lateral}.pa/", universal_gemination=True),
                                 "Алх'лха алх'pа")
        self.assertEqual(self.convert("/l ɫ aɫ ɮ ɬ̬ l̥ʷa l̥̩/"), "L l аll z z лхwа ăлх")

    def test_fricatives(self):
        for universal in (True, False):
            output, notes = self.converter.convert_text('/aɣ ta aç ta ax/',
                universal_gemination=universal, capitalize_lines=False)
            self.assertEqual(output, 'аγ tа аχ tа аkh')
            self.assertEqual(notes, [])

    def test_gn_position_and_prefixes(self):
        self.assertEqual(self.convert('/ɡna a.gna agna ag.na agn ga na/'),
                         "Гна а'гна аg'nа аg'nа аgn gа nа")
        syll = [{'token': 'g', 'vowel': False, 'prefix': '1'},
                {'token': 'n', 'vowel': False, 'prefix': '2'}]
        self.assertEqual(self.converter.render_syllable(syll), '1г2н')

    def test_closing_offglides_stay_with_the_nucleus(self):
        for ipa, nucleus, glide, onset in [
            ('aɪə', 'а', 'й', 'y'), ('aɪ̯ə', 'а', 'й', 'y'),
            ('aʊə', 'а', 'ў', 'w'), ('aʊ̯ə', 'а', 'ў', 'w'),
            ('aːɪə', 'á', 'й', 'y'), ('œːʉə', 'ő', 'ў', 'w'),
            ('æʏə', 'ә', 'й', 'y'), ('aø̯ə', 'а', 'й', 'y'),
            ('aȋə', 'а', 'й', 'y'),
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
                         "А'ɪ а'yă а'wă а'yă а'wă а'yă а'wă")
        self.assertEqual(self.convert('/pa.aɪə aʊə.ta aɪtə aɪstra/'),
                         "Pа'ай'ă аў'ă'tа ай'tă ай'сtра")
        self.assertEqual(self.convert('/aɪə-aʊə/', geminate_diphthong_glides=True),
                         "Ай'yă-аў'wă")
        self.assertEqual(self.convert('/aɪ ə, aʊ. ə/', geminate_diphthong_glides=True),
                         "Ай'yă, аў. ă")

    def test_optional_repairs_are_off_by_default(self):
        self.assertEqual(self.convert("/a pa/"), "А pа")
        self.assertEqual(self.convert("/aj a/"), "Ай а")
        self.assertEqual(self.convert("/ak a/"), "Аk а")

    def test_resyllabification(self):
        self.assertEqual(
            self.convert("/a pa/", resyllabify_output=True),
            "Аp'а",
        )

    def test_diphthong_glide_gemination(self):
        self.assertEqual(
            self.convert("/aj a/", geminate_diphthong_glides=True),
            "Ай'yа",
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
            ), "ɛй'yɛ ɛў'wɛ ɛ'yɛ ɛ'wɛ ɛй'yɛ ɛў'wɛ ɛй'yɛ ɛй'yɛ аd'yɛ "
               + ("аg'wɔd" if resyllabify else "а'gwɔd"))

    def test_strict_vowels_and_explicit_glides(self):
        self.assertEqual(self.convert(
            "/diuf di.uf djuf di̯uf diwf diu̯f aːiu ə.aei u̯ɔd aȋə/",
            strict_diphthongs=True, capitalize_lines=False,
        ), "dɪ'уff dɪ'уff dyуff dyуff dɪўff dɪўff á'ɪ'у ă'а'ɛ'ɪ wɔd ай'ă")
        self.assertEqual(self.convert("/diuf/"), "Dɪўff")
        self.assertEqual(self.convert("/aɪ̯ə-eje/", strict_diphthongs=True,
                                     geminate_diphthong_glides=True), "Ай'yă-ɛй'yɛ")

    def test_unmarked_output_ignores_boundaries_before_repair(self):
        for mark in ('.', '·', '|'):
            with self.subTest(mark=mark):
                self.assertEqual(self.convert(f'/di{mark}uf a{mark}jə/',
                    no_syllabification=True, geminate_diphthong_glides=True), "Dɪўff айyă")
                self.assertEqual(self.convert(f'/di{mark}uf/',
                    strict_diphthongs=True, no_syllabification=True), "Dɪуff")

    def test_unmarked_output_preserves_whitespace_and_blocks_extra_copies(self):
        self.assertEqual(self.convert(
            "  /aj/  \t/a/  /ak/ /a/\r\n/aw/\n\n/a/ /aw/, /a/ /ap.ta/-/ewe/  ",
            no_syllabification=True, resyllabify_output=True, universal_gemination=True,
            geminate_diphthong_glides=True, capitalize_lines=False,
        ), "  ай  \tyа  аk а\r\nаў\n\nа аў, а аptа-ɛўwɛ  ")
        self.assertEqual(self.convert("/aɪtə aɪə eje/", no_syllabification=True),
                         "Айtă айă ɛyɛ")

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
        self.assertEqual(text, tag + "ɛйyɛ\r\n\r\nDɪуff\r\n[chorus]")
        self.assertFalse(any("🎵" in note for note in notes))

    def test_bracket_majority_counts_nonblank_lines_across_the_song(self):
        source = "[aɪ]\n\n  \n[ewe]\na\n"
        self.assertEqual(self.convert(source), "Ай\n\n  \nɛ'wɛ\nА\n")
        self.assertEqual(self.convert("[aɪ]"), "Ай")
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
