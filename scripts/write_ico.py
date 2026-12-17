from PIL import Image
import struct, io, os


def build_ico(path, sizes, image):
    n = len(sizes)
    reserved = b'\x00\x00'
    ico_type = struct.pack('<H', 1)
    count = struct.pack('<H', n)
    hdr = reserved + ico_type + count

    dir_parts = b''
    bodies = b''
    for i, w in enumerate(sizes):
        im2 = image.resize((w, w), Image.LANCZOS)
        buf = io.BytesIO()
        im2.save(buf, format='PNG')
        body = buf.getvalue()
        assert body[:4] == b'\x89PNG'
        assert len(body) > 0
        # ICO directory entry layout (16 bytes):
        # 0: width (BYTE)
        # 1: height (BYTE)
        # 2: reserved (BYTE)
        # 3: reserved (BYTE)
        # 4-5: planes (WORD LE)
        # 6-7: bpp (WORD LE)
        # 8-11: size of image data (DWORD LE)
        dir_parts += struct.pack('<BB', w & 0xFF, w & 0xFF)
        dir_parts += b'\x00\x00'
        dir_parts += struct.pack('<HH', 1, 32)
        dir_parts += struct.pack('<I', len(body))
        bodies += body

    with open(path, 'wb') as f:
        f.write(hdr + dir_parts + bodies)
    return hdr + dir_parts + bodies


SRC_PNG = 'projects/POS/standard/src-tauri/icons/icon.png'
ICO_DST = 'projects/PlanInc/src/public/favicon.ico'

im = Image.open(SRC_PNG).convert('RGBA')
data = build_ico(ICO_DST, [16, 32, 48, 64, 128, 256], im)
print('wrote', ICO_DST, len(data))
d = open(ICO_DST, 'rb').read()
n_entries = struct.unpack('<H', d[4:6])[0]
print('ico entries in file', n_entries)
for i in range(n_entries):
    eoff = 6 + i * 16
    w = d[eoff]
    h = d[eoff + 1]
    reserved1 = d[eoff + 2]
    reserved2 = d[eoff + 3]
    planes = struct.unpack('<H', d[eoff + 4:eoff + 6])[0]
    bpp = struct.unpack('<H', d[eoff + 6:eoff + 8])[0]
    size = struct.unpack('<I', d[eoff + 8:eoff + 12])[0]
    print('entry', i, 'w', w, 'h', h, 'res', reserved1, reserved2, 'planes', planes, 'bpp', bpp, 'size', size)
