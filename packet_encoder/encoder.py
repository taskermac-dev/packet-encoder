"""Frame encoding for a simple length-prefixed packet format."""

import struct

MAX_PAYLOAD = 65535


def checksum(payload: bytes) -> int:
    return sum(payload) % 256


def encode(kind: int, payload: bytes) -> bytes:
    if not 0 <= kind <= 255:
        raise ValueError("kind must fit in one byte")
    if len(payload) > MAX_PAYLOAD:
        raise ValueError("payload too large")
    header = struct.pack(">BH", kind, len(payload))
    return header + payload + bytes([checksum(payload)])


def decode(frame: bytes) -> tuple[int, bytes]:
    if len(frame) < 4:
        raise ValueError("frame too short")
    kind, length = struct.unpack(">BH", frame[:3])
    payload = frame[3:-1]
    if len(payload) != length:
        raise ValueError("length mismatch")
    if frame[-1] != checksum(payload):
        raise ValueError("bad checksum")
    return kind, payload


def split_frames(stream: bytes) -> list[bytes]:
    frames = []
    offset = 0
    while offset + 3 <= len(stream):
        length = struct.unpack(">H", stream[offset + 1 : offset + 3])[0]
        end = offset + 3 + length + 1
        if end > len(stream):
            break
        frames.append(stream[offset:end])
        offset = end
    return frames
