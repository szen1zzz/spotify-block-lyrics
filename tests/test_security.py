import io
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from spotify_block_lyrics import renderer as r


class SecurityProperties(unittest.TestCase):
    def test_terminal_control_sequences_are_removed(self):
        value = "\x1b[2J\x1b[31mSYNTHETIC\x1b[0m\x1b]0;UNTRUSTED TITLE\x07 WORD"
        self.assertEqual(r.clean(value), "SYNTHETIC WORD")
        self.assertNotIn("\x1b", r.clean("\x1bmalformed"))

    def test_metadata_is_not_executed(self):
        with (
            tempfile.TemporaryDirectory() as folder,
            patch.object(Path, "home", return_value=Path(folder)),
        ):
            stream = r.Stream()
            metadata = (
                "\x1f".join(
                    [
                        "TEST ARTIST",
                        "$(untrusted text); TEST",
                        "ALBUM",
                        "10000000",
                        "1000000",
                        "Playing",
                        "/test",
                    ]
                )
                + "\n"
            )
            result = SimpleNamespace(returncode=0, stdout=metadata, stderr="")
            with patch.object(r.subprocess, "run", return_value=result) as process:
                key, _, _ = stream.read_player()
            command = process.call_args.args[0]
            self.assertIsInstance(command, list)
            self.assertEqual(command[:3], ["playerctl", "--player=spotify", "metadata"])
            self.assertNotIn(key[1], command)
            self.assertFalse(process.call_args.kwargs.get("shell", False))

    def test_requests_are_https_bounded_and_do_not_send_credentials(self):
        with (
            tempfile.TemporaryDirectory() as folder,
            patch.object(Path, "home", return_value=Path(folder)),
        ):
            stream = r.Stream()

            class BoundedResponse(io.BytesIO):
                def read(self, size=-1):
                    self.read_limit = size
                    return super().read(size)

            response = BoundedResponse(json.dumps({"id": 1}).encode())
            with patch.object(
                r.urllib.request, "urlopen", return_value=response
            ) as request:
                data = stream.request(
                    "get",
                    {"artist_name": "TEST ARTIST", "track_name": "SYNTHETIC TEXT"},
                )
            self.assertEqual(data, {"id": 1})
            self.assertGreater(response.read_limit, 0)
            self.assertLessEqual(response.read_limit, 2_000_000)
            parameters = request.call_args
            self.assertTrue(
                parameters.args[0].full_url.startswith("https://lrclib.net/api/")
            )
            self.assertEqual(parameters.kwargs["timeout"], 10)
            headers = dict(parameters.args[0].header_items())
            self.assertNotIn("Authorization", headers)
            self.assertNotIn("Cookie", headers)

    def test_calibration_files_stay_in_application_config_directory(self):
        with (
            tempfile.TemporaryDirectory() as folder,
            patch.object(Path, "home", return_value=Path(folder)),
        ):
            stream = r.Stream()
            stream.current_key = (
                "ARTIST",
                "../../SYNTHETIC TITLE",
                "ALBUM",
                "10000000",
            )
            stream.nudge(0.1)
            stream.close()
            files = [
                path.relative_to(folder).as_posix()
                for path in Path(folder).rglob("*")
                if path.is_file()
            ]
            self.assertEqual(files, [".config/spotify-block-lyrics/sync-offsets.json"])


if __name__ == "__main__":
    unittest.main()
