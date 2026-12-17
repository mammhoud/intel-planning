from PIL import Image
import struct, io

SRC = 'projects/POS/standard/src-tauri/icons/icon.png'
DST = 'projects/PlanInc/src/public/favicon.ico'

def write_png_body(im, w):
    im2 = im.resize((w, w), Image.LANCZOS)
    buf = io.BytesIO()
    im2.save(buf, format='PNG')
    return buf.getvalue()

def build_ico(path, sizes, im):
    entries = []
    for w in sizes:
        body = write_png_body(im, w)
        assert body[:4] == b'\x89PNG'
        entries.append((w, body))
    n = len(entries)
    hdr = struct.pack('<H', 0) + struct.pack('<H', 1) + struct.pack('<H', n)
    dir = b''
    bodies = b''
    for w, body in entries:
        w_byte = int(w) & 0xFF
        size = len(body)
        d = bytes([w_byte, w_byte])
        d += b'\x00\x00'
        d += struct.pack('<HH', 1, 32)
        d += struct.pack('<I', size)
        dir += d
        bodies += body
    data = hdr + dir + bodies
    with open(path, 'wb') as f:
        f.write(data)
    return data

im = Image.open(SRC).convert('RGBA')
data = build_ico(DST, [16, 32, 48, 64, 128, 256], im)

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
