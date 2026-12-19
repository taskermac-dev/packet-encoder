import pytest

from packet_encoder.encoder import MAX_PAYLOAD, decode, encode, split_frames


def test_round_trip():
    assert decode(encode(7, b"hello")) == (7, b"hello")


def test_kind_out_of_range():
    with pytest.raises(ValueError):
        encode(300, b"x")


def test_payload_too_large():
    with pytest.raises(ValueError):
        encode(1, b"x" * (MAX_PAYLOAD + 1))


def test_short_frame():
    with pytest.raises(ValueError):
        decode(b"\x01")


def test_bad_checksum():
    frame = bytearray(encode(1, b"abc"))
    frame[-1] ^= 0xFF
    with pytest.raises(ValueError):
        decode(bytes(frame))


def test_split_frames():
    stream = encode(1, b"a") + encode(2, b"bc") + b"\x03\x00"
    assert split_frames(stream) == [encode(1, b"a"), encode(2, b"bc")]
