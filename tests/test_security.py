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
            response.status = 200
            with patch.object(r.http.client, "HTTPSConnection") as factory:
                connection = factory.return_value
                connection.getresponse.return_value = response
                data = stream.request("get", {"track_name": "SYNTHETIC TEXT"})
            self.assertEqual(data, {"id": 1})
            self.assertGreater(response.read_limit, 0)
            self.assertLessEqual(response.read_limit, 2_000_001)
            factory.assert_called_once_with("lrclib.net", timeout=10)
            arguments = connection.request.call_args
            self.assertEqual(arguments.args[0], "GET")
            self.assertTrue(arguments.args[1].startswith("/api/get?"))
            self.assertNotIn("Authorization", arguments.kwargs["headers"])
            self.assertNotIn("Cookie", arguments.kwargs["headers"])
            connection.close.assert_called_once()

    def test_redirects_and_unexpected_api_paths_are_rejected(self):
        with (
            tempfile.TemporaryDirectory() as folder,
            patch.object(Path, "home", return_value=Path(folder)),
        ):
            stream = r.Stream()
            with patch.object(r.http.client, "HTTPSConnection") as factory:
                with self.assertRaises(ValueError):
                    stream.request("https://example.invalid/unexpected")
                factory.assert_not_called()
                response = SimpleNamespace(
                    status=302,
                    reason="Found",
                    getheaders=lambda: [("Location", "https://example.invalid/")],
                )
                factory.return_value.getresponse.return_value = response
                with self.assertRaises(r.LyricsHTTPError):
                    stream.request("get")
                self.assertEqual(factory.return_value.request.call_count, 1)
                factory.return_value.close.assert_called_once()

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
