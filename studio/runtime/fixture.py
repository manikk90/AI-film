"""Write a synthetic, person-free QC fixture using only the standard library."""
from pathlib import Path
import struct
import zlib


def chunk(name, data):
    return (struct.pack('>I', len(data)) + name + data
            + struct.pack('>I', zlib.crc32(name + data)))


def pixel(x, y):
    if (x - 90) ** 2 + (y - 124) ** 2 < 42 ** 2:
        return bytes((225, 113, 51))
    if 161 < x < 209 and 57 < y < 116:
        return bytes((61, 100, 132))
    if y > 93:
        return bytes((124, 135, 125) if (x // 24 + y // 16) % 2 else (156, 173, 147))
    return bytes((155, 185, 221))


if __name__ == '__main__':
    rows = b''.join(b'\0' + b''.join(pixel(x, y) for x in range(320)) for y in range(180))
    with Path('proof.png').open('xb') as f:
        f.write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', 320, 180, 8, 2, 0, 0, 0))
                + chunk(b'IDAT', zlib.compress(rows)) + chunk(b'IEND', b''))
