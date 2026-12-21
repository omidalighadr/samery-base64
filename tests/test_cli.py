from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


def run_cli(*arguments, input_bytes=None):
    return subprocess.run(
        [sys.executable, "-m", "samery_base64", *arguments],
        input=input_bytes if input_bytes is not None else b"",
        capture_output=True,
        timeout=10,
    )


class CLITests(unittest.TestCase):
    def test_encode_and_decode_text(self):
        encoded = run_cli("encode", "Hello, Samery!")
        self.assertEqual(
            (encoded.returncode, encoded.stdout), (0, b"SGVsbG8sIFNhbWVyeSE=\n")
        )
        decoded = run_cli("decode", "SGVsbG8sIFNhbWVyeSE=")
        self.assertEqual((decoded.returncode, decoded.stdout), (0, b"Hello, Samery!"))

    def test_binary_pipe_round_trip(self):
        original = b"\x00\xff\x80\n"
        encoded = run_cli("encode", "--url-safe", "--no-padding", input_bytes=original)
        self.assertEqual(encoded.returncode, 0)
        decoded = run_cli("decode", input_bytes=encoded.stdout)
        self.assertEqual((decoded.returncode, decoded.stdout), (0, original))

    def test_file_round_trip(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input file.bin"
            source.write_bytes(bytes(range(256)))
            encoded = run_cli("encode", "--file", str(source))
            self.assertEqual(encoded.returncode, 0)
            encoded_file = Path(directory) / "encoded.txt"
            encoded_file.write_bytes(encoded.stdout)
            decoded = run_cli("decode", "--file", str(encoded_file))
            self.assertEqual(
                (decoded.returncode, decoded.stdout), (0, source.read_bytes())
            )

    def test_malformed_input_is_not_printed(self):
        result = run_cli("decode", "not-base64!")
        self.assertEqual((result.returncode, result.stdout), (1, b""))
        self.assertIn(b"Invalid Base64", result.stderr)
        self.assertNotIn(b"not-base64!", result.stderr)

    def test_missing_file_and_conflicting_arguments(self):
        with tempfile.TemporaryDirectory() as directory:
            path = str(Path(directory) / "missing")
            result = run_cli("decode", "--file", path)
            self.assertEqual((result.returncode, result.stdout), (2, b""))
            self.assertNotIn(path.encode(), result.stderr)
            conflict = run_cli("encode", "text", "--file", path)
            self.assertEqual(conflict.returncode, 2)

    def test_version(self):
        result = run_cli("--version")
        self.assertEqual(
            (result.returncode, result.stdout), (0, b"samery-base64 0.1.0\n")
        )
