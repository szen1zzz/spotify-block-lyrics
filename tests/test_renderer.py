import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from spotify_block_lyrics import renderer as r
from spotify_block_lyrics.cli import terminal_command


class RenderingTests(unittest.TestCase):
    def test_blocks_and_alignment(self):
        rows = r.render("AM", 1, 1)
        self.assertEqual(len({len(row) for row in rows}), 1)
        for index, row in enumerate(rows):
            self.assertEqual(
                row.replace("█", "1").replace(" ", "0"),
                r.FONT["A"][index] + "0" + r.FONT["M"][index],
            )

    def test_window_sizes(self):
        for width, height in [(60, 18), (80, 24), (110, 32), (160, 50)]:
            for word in ["WORD", "SYNCHRONIZATION", "ZAŻÓŁĆ"]:
                rows = r.layout(word, width, height)
                self.assertTrue(rows)
                self.assertLessEqual(max(map(len, rows)), width - 4)
                self.assertLessEqual(len(rows), height - 4)
                self.assertLessEqual(set("".join(rows)), {"█", " "})

    def test_exact_word_times(self):
        words, estimated = r.word_timeline(
            [(1, "<00:01.00>ONE <00:01.25>WORD"), (2, "")], 4
        )
        self.assertEqual(words[:2], [(1.0, "ONE"), (1.25, "WORD")])
        self.assertFalse(estimated)

    def test_estimates_contain_single_words(self):
        words, estimated = r.word_timeline([(1, "ONE LONGER WORD"), (4, "")], 6)
        self.assertTrue(estimated)
        self.assertTrue(all(len(word.split()) <= 1 for _, word in words))
        self.assertEqual(words, sorted(words))

    def test_matching_excludes_other_versions(self):
        key = ("TEST ARTIST, GUEST", "TEST TITLE", "TEST ALBUM", "200000000")
        record = dict(
            id=1,
            trackName="TEST TITLE (feat. GUEST)",
            artistName="TEST ARTIST",
            albumName="TEST ALBUM",
            duration=200,
            hasSyncedLyrics=True,
        )
        self.assertEqual(r.choose_timed_record([record], key), record)
        self.assertIsNone(
            r.choose_timed_record([{**record, "trackName": "TEST TITLE (live)"}], key)
        )
        self.assertIsNone(r.choose_timed_record([{**record, "duration": 190}], key))

    def test_saved_offset_is_specific_to_track(self):
        with (
            tempfile.TemporaryDirectory() as folder,
            patch.object(Path, "home", return_value=Path(folder)),
        ):
            stream = r.Stream()
            stream.current_key = ("ARTIST", "TITLE", "ALBUM", "10000000")
            stream.nudge(0.1)
            stream.close()
            restored = r.Stream()
            restored.current_key = stream.current_key
            self.assertEqual(restored.offset(), 0.1)
            restored.current_key = ("OTHER", "OTHER", "OTHER", "10000000")
            self.assertEqual(restored.offset(), 0)

    def test_normal_window_command(self):
        with patch(
            "shutil.which",
            side_effect=lambda name: "/usr/bin/urxvt" if name == "urxvt" else None,
        ):
            command = terminal_command(["python3", "-m", "spotify_block_lyrics"])
        self.assertIn("-geometry", command)
        self.assertFalse(any("fullscreen" in argument for argument in command))


if __name__ == "__main__":
    unittest.main()
