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
        expected = "Сwэt σɔң fall all κνіkht гнat hwéll wòрd рαιd рò'tă fá'dăр θaңk ya aй aў ža"
        self.assertEqual(self.convert(source), expected)

    def test_contextual_consonants(self):
        self.assertEqual(self.convert("/sa sta as hɔrs/"), "Σa сta aß hɔрß")
        self.assertEqual(self.convert("/fa af af.a a.fa/"), "Fa aff aff'a a'fa")
        self.assertEqual(self.convert("/la al ɫa aɫ al.a a.la/"), "La all la all all'a a'la")

    def test_contextual_glides(self):
        self.assertEqual(self.convert("/ja nja aj aɪ ɔɪ ajm/"), "Ya nya aй aй ɔй aйm")
        self.assertEqual(self.convert("/wa aw aʊ awt ʍa/"), "Wa aў aў aўt hwa")

    def test_initial_clusters_and_undertie(self):
        self.assertEqual(self.convert("/knɪxt gnat/"), "Κνіkht гнat")
        self.assertEqual(self.convert("/a‿ta/"), "A'ta")

    def test_core_vowel_bins(self):
        for ipa, short, long in [
            ('ø', 'ö', 'ő'), ('œ', 'ö', 'ő'), ('y', 'ü', 'ű'), ('ʏ', 'ü', 'ű'),
            ('ɤ', 'ơ', 'ơ'), ('ɯ', 'ư', 'ư'), ('ʌ', 'ă', 'ă'),
            ('æ', 'ә', 'αι'), ('a', 'a', 'á'), ('ä', 'а', 'á'), ('ɑ', 'ա', 'á'),
            ('ɐ', 'а', 'á'), ('ʊ', 'ұ', 'ú'), ('ʉ', 'ұ', 'ú'), ('ɛ', 'э', 'αι'),
            ('e', 'э', 'é'), ('i', 'і', 'í'), ('o', 'ɔ', 'ó'), ('u', 'у', 'ú'),
        ]:
            with self.subTest(ipa=ipa):
                self.assertEqual(self.convert(f'/{ipa} {ipa}ː/', capitalize_lines=False),
                                 f'{short} {long}')
        self.assertEqual([ord(ch) for ch in self.convert('/æ a ä ɑ/', capitalize_lines=False)[::2]],
                         [0x04D9, 0x0061, 0x0430, 0x0561])

    def test_open_vowel_spelling_survives_normalization(self):
        self.assertEqual(self.convert('/ä ä a̠ ɑ̟ ɑ̈ ɑ a æ/'), 'А а а а а ա a ә')
        self.assertEqual(self.convert('/äj äw ɑj æw ã ä̃/'), 'Ай аў աй әў a а')
        self.assertEqual(self.convert('/æ/\n/a/\n/ä/\n/ɑ/\n/ʊ/\n/u/'),
                         'Ә\nA\nА\nԱ\nҰ\nУ')

    def test_explicit_vowels_and_glides_with_new_short_bins(self):
        self.assertEqual(self.convert('/ä.ʊ ɑ.u æ.ɯ a.ɤ/', strict_diphthongs=True),
                         "А'ұ ա'у ә'ư a'ơ")
        self.assertEqual(self.convert('/ä.ʊ ɑ.u æ.ɯ a.ɤ/', strict_diphthongs=True,
                                      no_syllabification=True), 'Аұ աу әư aơ')
        self.assertEqual(self.convert('/äʊ̯ aʊ̯ ɑʊ̯ æʊ̯/'), 'Аў aў աў әў')

    def test_remaining_ipa_chart_vowel_fallbacks(self):
        self.assertEqual(self.convert('/ɘ ɘː ɶ ɶː ɒ ɒː œ œː/'), 'Ă ă ö ő ɔ ò ö ő')

    def test_back_unrounded_nuclei_and_glides(self):
        self.assertEqual(self.convert("/ɤ̟d ɯ̽t kʌt ɐ ɑ ɒ/"), "Ơd ưt kăt а ա ɔ")
        self.assertEqual(self.convert("/ɯj ɤw aɯ̯ ɤ̯a/", strict_diphthongs=True),
                         "Ưй ơў aў wa")

    def test_long_a_uses_acute_across_the_open_a_bin(self):
        self.assertEqual(self.convert("/aː ɑː ɐː ʌː æː ɛː a æ/"), "Á á á ă αι αι a ә")
        self.assertEqual(self.convert("/aːɪə/", geminate_diphthong_glides=True), "Áй'yă")

    def test_voiceless_laterals_are_one_unit(self):
        for lateral in ('ɬ', 'l̥', 'l̊', 'ɫ̥', 'ɭ̊', 'ʎ̥', 'ʟ̥', 'ɺ̥', 'ɮ̥', 'ꞎ', '𝼆', '𝼄', '𝼓'):
            with self.subTest(lateral=lateral):
                output, notes = self.converter.convert_text(
                    f"/{lateral}aː aː{lateral} a{lateral}a/")
                self.assertEqual(output, "Лхá áлх a'лхa")
                self.assertEqual(notes, [])
                self.assertEqual(self.convert(f"/a{lateral}a/", no_syllabification=True), "Aлхa")
                self.assertEqual(self.convert(f"/a{lateral}.a a{lateral}.pa/", universal_gemination=True),
                                 "Aлх'лхa aлх'pa")
        self.assertEqual(self.convert("/l ɫ aɫ ɮ ɬ̬ l̥ʷa l̥̩/"), "L l all z z лхwa ăлх")

    def test_fricatives(self):
        for universal in (True, False):
            output, notes = self.converter.convert_text('/aɣ ta aç ta ax/',
                universal_gemination=universal, capitalize_lines=False)
            self.assertEqual(output, 'aγ ta aχ ta akh')
            self.assertEqual(notes, [])

    def test_gn_position_and_prefixes(self):
        self.assertEqual(self.convert('/ɡna a.gna agna ag.na agn ga na/'),
                         "Гнa a'гнa ag'na ag'na agn ga na")
        syll = [{'token': 'g', 'vowel': False, 'prefix': '1'},
                {'token': 'n', 'vowel': False, 'prefix': '2'}]
        self.assertEqual(self.converter.render_syllable(syll), '1г2н')

    def test_closing_offglides_stay_with_the_nucleus(self):
        for ipa, nucleus, glide, onset in [
            ('aɪə', 'a', 'й', 'y'), ('aɪ̯ə', 'a', 'й', 'y'),
            ('aʊə', 'a', 'ў', 'w'), ('aʊ̯ə', 'a', 'ў', 'w'),
            ('aːɪə', 'á', 'й', 'y'), ('œːʉə', 'ő', 'ў', 'w'),
            ('æʏə', 'ә', 'й', 'y'), ('aø̯ə', 'a', 'й', 'y'),
            ('aȋə', 'a', 'й', 'y'),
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
                         "A'і a'yă a'wă a'yă a'wă a'yă a'wă")
        self.assertEqual(self.convert('/pa.aɪə aʊə.ta aɪtə aɪstra/'),
                         "Pa'aй'ă aў'ă'ta aй'tă aй'сtрa")
        self.assertEqual(self.convert('/aɪə-aʊə/', geminate_diphthong_glides=True),
                         "Aй'yă-aў'wă")
        self.assertEqual(self.convert('/aɪ ə, aʊ. ə/', geminate_diphthong_glides=True),
                         "Aй'yă, aў. ă")

    def test_optional_repairs_are_off_by_default(self):
        self.assertEqual(self.convert("/a pa/"), "A pa")
        self.assertEqual(self.convert("/aj a/"), "Aй a")
        self.assertEqual(self.convert("/ak a/"), "Ak a")

    def test_resyllabification(self):
        self.assertEqual(
            self.convert("/a pa/", resyllabify_output=True),
            "Ap'a",
        )

    def test_diphthong_glide_gemination(self):
        self.assertEqual(
            self.convert("/aj a/", geminate_diphthong_glides=True),
            "Aй'ya",
        )

    def test_universal_gemination_and_fallback(self):
        self.assertEqual(
            self.convert("/ak a/", universal_gemination=True),
            "Ak'ka",
        )
        self.assertEqual(
            self.convert("/ak ta/", universal_gemination=True),
            "Ack ta",
        )

    def test_intervocalic_glide_copy_precedes_onset_assignment(self):
        for resyllabify in (False, True):
            self.assertEqual(self.convert(
                "/eje ewe e.je e.we ej.e ew.e eɪ̯e ejje adjɛ agwɔd/",
                geminate_diphthong_glides=True, resyllabify_output=resyllabify,
            ), "Эй'yэ эў'wэ э'yэ э'wэ эй'yэ эў'wэ эй'yэ эй'yэ ad'yэ "
               + ("ag'wɔd" if resyllabify else "a'gwɔd"))

    def test_strict_vowels_and_explicit_glides(self):
        self.assertEqual(self.convert(
            "/diuf di.uf djuf di̯uf diwf diu̯f aːiu ə.aei u̯ɔd aȋə/",
            strict_diphthongs=True, capitalize_lines=False,
        ), "dі'уff dі'уff dyуff dyуff dіўff dіўff á'і'у ă'a'э'і wɔd aй'ă")
        self.assertEqual(self.convert("/diuf/"), "Dіўff")
        self.assertEqual(self.convert("/aɪ̯ə-eje/", strict_diphthongs=True,
                                     geminate_diphthong_glides=True), "Aй'yă-эй'yэ")

    def test_unmarked_output_ignores_boundaries_before_repair(self):
        for mark in ('.', '·', '|'):
            with self.subTest(mark=mark):
                self.assertEqual(self.convert(f'/di{mark}uf a{mark}jə/',
                    no_syllabification=True, geminate_diphthong_glides=True), "Dіўff aйyă")
                self.assertEqual(self.convert(f'/di{mark}uf/',
                    strict_diphthongs=True, no_syllabification=True), "Dіуff")

    def test_unmarked_output_preserves_whitespace_and_blocks_extra_copies(self):
        self.assertEqual(self.convert(
            "  /aj/  \t/a/  /ak/ /a/\r\n/aw/\n\n/a/ /aw/, /a/ /ap.ta/-/ewe/  ",
            no_syllabification=True, resyllabify_output=True, universal_gemination=True,
            geminate_diphthong_glides=True, capitalize_lines=False,
        ), "  aй  \tya  ak a\r\naў\n\na aў, a apta-эўwэ  ")
        self.assertEqual(self.convert("/aɪtə aɪə eje/", no_syllabification=True),
                         "Aйtă aйă эyэ")

    def test_unmarked_output_preserves_phoneme_spellings(self):
        text = "/af al afa ala af.a a.la fa la afla aɸa aɫa ap ata at.ta/"
        expected = "Aff all affa alla affa alla fa la afla affa alla ap ata atta"
        for universal in (False, True):
            self.assertEqual(self.convert(text, no_syllabification=True,
                                          universal_gemination=universal), expected)
        self.assertEqual(self.convert("/afa ala/"), "A'fa a'la")

    def test_suno_tags_are_verbatim_with_all_structural_options(self):
        tag = "  [verse 1: cafe\u0301 🎵]\t\r\n"
        source = tag + "eje\r\n\r\ndiuf\r\n[chorus]"
        text, notes = self.converter.convert_text(source, strict_diphthongs=True,
            no_syllabification=True, geminate_diphthong_glides=True,
            universal_gemination=True, resyllabify_output=True)
        self.assertEqual(text, tag + "Эйyэ\r\n\r\nDіуff\r\n[chorus]")
        self.assertFalse(any("🎵" in note for note in notes))

    def test_bracket_majority_counts_nonblank_lines_across_the_song(self):
        source = "[aɪ]\n\n  \n[ewe]\na\n"
        self.assertEqual(self.convert(source), "Aй\n\n  \nЭ'wэ\nA\n")
        self.assertEqual(self.convert("[aɪ]"), "Aй")
        self.assertEqual(self.convert("[verse]\na"), "[verse]\nA")
        self.assertEqual(self.convert("[verse]\na\na"), "[verse]\nA\nA")
        self.assertEqual(self.convert(" \n\t"), " \n\t")

    def test_only_wholly_bracketed_lines_bypass_conversion(self):
        self.assertEqual(self.convert("[a] a [a]\n[verse]\na"),
                         "A a a\n[verse]\nA")
        self.assertEqual(self.convert("[quiet [echo]] [repeat]\na"),
                         "[quiet [echo]] [repeat]\nA")

    def test_notes_reset_between_calls(self):
        _, first_notes = self.converter.convert_text("/aɪ/")
        _, second_notes = self.converter.convert_text("/a/")
        self.assertTrue(first_notes)
        self.assertEqual(second_notes, [])


if __name__ == "__main__":
    unittest.main()
