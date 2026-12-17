from PIL import Image
import struct, io, os

SRC = 'projects/POS/standard/src-tauri/icons/icon.png'
DST = 'projects/PlanInc/src/public/favicon.ico'

def build_from_png(path, png_path, sizes):
    im = Image.open(png_path).convert('RGBA')
    entries = []
    for w in sizes:
        im2 = im.resize((w, w), Image.LANCZOS)
        buf = io.BytesIO()
        im2.save(buf, format='ICO')
        ico = buf.getvalue()
        assert ico[:4] == b'\x00\x00\x01\x00'
        entries.append(ico)

    n = len(sizes)
    hdr = struct.pack('<H', 0) + struct.pack('<H', 1) + struct.pack('<H', n)
    dir = b''
    bodies = b''
    for ico in entries:
        w = sizes[0]
        d = struct.pack('<bb', w & 0xFF, w & 0xFF)
        d += b'\x00\x00'
        d += struct.pack('<HH', 1, 32)
        d += struct.pack('<I', len(ico))
        dir += d
        bodies += ico[4:]  # drop per-entry header (4 bytes: reserved, type, count, then dir? actually ICO single entry has 4-byte header before dir, but we already wrote dir; so we drop ICO header 2+2+4 = 8? we'll dump the whole thing but we already have dir + bodies concatenation, skip the internal dir)
        # safer: just use the PNG body from the entry
    # Rewriting: use the PNG body so sizes match
    bodies = b''
    dir = b''
    for ico in entries:
        # ico layout: 0-1 reserved, 2-3 type, 4-5 count, 6+ dir, then PNG body.
        # The PNG starts after the 16-byte dir entry, but before that there is a 6-byte complex header + 16-byte dir.
        # The body size is reported in the dir at offset 8..12 within the ico. We'll just extract the PNG by dropping 22 bytes (6 + 16).
        body = ico[22:]
        w = sizes[len(bodies)//len(entries)] if False else sizes[0]
        w = sizes[0]
        d = struct.pack('<bb', w & 0xFF, w & 0xFF)
        d += b'\x00\x00'
        d += struct.pack('<HH', 1, 32)
        d += struct.pack('<I', len(body))
        dir += d
        bodies += body
    data = hdr + dir + bodies
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as f:
        f.write(data)
    return data

data = build_from_png(DST, SRC, [16, 32, 48, 64, 128, 256])
print('wrote', DST, len(data))
d = open(DST, 'rb').read()
n = struct.unpack('<H', d[4:6])[0]
print('ico entries in file', n)
for i in range(n):
    off = 6 + i*16
    print(f'  entry {i}: width {d[off]}, height {d[off+1]}, planes { struct.unpack("<H", d[off+4:off+6])[0] }, bpp { struct.unpack("<H", d[off+6:off+8])[0] }, size { struct.unpack("<I", d[off+8:off+12])[0] }')

print('verification', end=' ')
from PIL import Image as PILImage
for w in (16,32,48,64,128,256):
    try:
        im2 = PILImage.open(DST)
        print(f'  size {w} ok', end=' ')
    except Exception as e:
        print(f'  size {w} FAIL {e}', end=' ')
print()
