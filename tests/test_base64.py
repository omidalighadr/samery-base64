import base64
import unittest

from samery_base64 import decode_text, encode_bytes, encode_text


class Base64Tests(unittest.TestCase):
    def test_standard_vectors(self):
        for raw, encoded in (
            (b"", ""),
            (b"f", "Zg=="),
            (b"fo", "Zm8="),
            (b"foo", "Zm9v"),
            (b"foob", "Zm9vYg=="),
            (b"foobar", "Zm9vYmFy"),
        ):
            with self.subTest(raw=raw):
                self.assertEqual(encode_bytes(raw), encoded)
                self.assertEqual(decode_text(encoded), raw)
                self.assertEqual(decode_text(encoded.rstrip("=")), raw)

    def test_text_unicode_round_trip(self):
        value = "سلام Samery 🎵 café"
        for url_safe in (False, True):
            for no_padding in (False, True):
                encoded = encode_text(value, url_safe=url_safe, no_padding=no_padding)
                self.assertEqual(decode_text(encoded).decode("utf-8"), value)

    def test_binary_alphabets_and_optional_padding(self):
        data = b"\xfb\xff"
        self.assertEqual(encode_bytes(data), "+/8=")
        self.assertEqual(encode_bytes(data, url_safe=True), "-_8=")
        self.assertEqual(encode_bytes(data, url_safe=True, no_padding=True), "-_8")
        for value in ("+/8=", "+/8", "-_8=", "-_8"):
            self.assertEqual(decode_text(value), data)

    def test_every_byte_round_trip(self):
        data = bytes(range(256))
        self.assertEqual(encode_bytes(data), base64.b64encode(data).decode("ascii"))
        self.assertEqual(decode_text(encode_bytes(data)), data)

    def test_wrapped_input(self):
        self.assertEqual(decode_text(" Zm9v\r\n YmFy\t"), b"foobar")
        self.assertEqual(decode_text("   \n"), b"")

    def test_invalid_inputs(self):
        for value in ("A", "A+_A", "Zg=", "Zg===", "Zh==", "AA.A", "Zg==foo", "آ"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                decode_text(value)
