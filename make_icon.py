import os
import math
import zlib
import struct


def ensure_icon(filename="icon.png"):
    if os.path.exists(filename):
        return filename
    w, h = 512, 512
    px_size = 16
    grid = w // px_size
    cx, cy = grid / 2.0 - 0.5, grid / 2.0 - 0.5
    raw = bytearray()

    for y in range(h):
        raw.append(0)
        gy = y // px_size
        for x in range(w):
            gx = x // px_size
            r, g, b = 14, 12, 34 + int((gy / grid) * 48)
            if gx == 0 or gx == grid - 1 or gy == 0 or gy == grid - 1:
                r, g, b = 20, 220, 255
            else:
                dx, dy = gx - cx, gy - cy
                dist = math.hypot(dx, dy)
                if 8.5 <= dist <= 12.2:
                    r, g, b = 20, 22, 28
                    if 11.2 <= dist <= 11.8 and (gx + gy) % 2 == 0:
                        r, g, b = 50, 56, 70
                elif 7.4 <= dist < 8.5:
                    r, g, b = 20, 220, 255
                elif 2.3 <= dist < 7.4:
                    ang = (math.degrees(math.atan2(dy, dx)) + 360) % 60
                    if ang < 13 or ang > 47:
                        r, g, b = 225, 232, 245
                    elif 4.2 <= dist <= 6.8 and -35 <= math.degrees(math.atan2(dy, dx)) <= 35:
                        r, g, b = 245, 70, 25
                    else:
                        r, g, b = 34, 38, 52
                elif dist < 2.3:
                    r, g, b = 20, 220, 255 if dist > 1.3 else 22
            raw.extend((r, g, b, 255))

    def chunk(tag, data):
        return struct.pack("!I", len(data)) + tag + data + struct.pack("!I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack("!IIBBBBB", w, h, 8, 6, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b"")
    with open(filename, "wb") as f:
        f.write(png)
    return filename


if __name__ == "__main__":
    if os.path.exists("icon.png"):
        os.remove("icon.png")
    ensure_icon()
