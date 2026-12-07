"""Minimal HEIC (HEVC grid) -> JPEG decoder using ffmpeg's hevc decoder.
Usage: python3 -I heic2jpg.py <in.heic> <out.jpg> <tmpdir>"""
import struct, subprocess, sys, os
from PIL import Image

def boxes(buf, start, end):
    p = start
    while p + 8 <= end:
        size, typ = struct.unpack('>I4s', buf[p:p+8])
        hdr = 8
        if size == 1:
            size = struct.unpack('>Q', buf[p+8:p+16])[0]; hdr = 16
        elif size == 0:
            size = end - p
        yield typ.decode('latin1'), p, p + hdr, p + size
        p += size

def find(buf, start, end, name):
    for t, s, c, e in boxes(buf, start, end):
        if t == name:
            return s, c, e
    return None

def main(src, dst, tmp):
    buf = open(src, 'rb').read()
    _, mc, me = find(buf, 0, len(buf), 'meta')
    mc += 4  # full box
    # primary item
    _, c, e = find(buf, mc, me, 'pitm')
    ver = buf[c]; primary = struct.unpack('>H', buf[c+4:c+6])[0] if ver == 0 else struct.unpack('>I', buf[c+4:c+8])[0]
    # item infos
    _, c, e = find(buf, mc, me, 'iinf')
    ver = buf[c]; c += 4
    c += 2 if ver == 0 else 4
    types = {}
    for t, s, cc, ee in boxes(buf, c, e):
        v = buf[cc]
        if v >= 2:
            iid = struct.unpack('>H', buf[cc+4:cc+6])[0] if v == 2 else struct.unpack('>I', buf[cc+4:cc+8])[0]
            off = cc + (6 if v == 2 else 8) + 2
            types[iid] = buf[off:off+4].decode('latin1')
    r_idat = find(buf, mc, me, 'idat')
    idat = buf[r_idat[1]:r_idat[2]] if r_idat else b''
    # locations
    _, c, e = find(buf, mc, me, 'iloc')
    ver = buf[c]; c += 4
    a, b = buf[c], buf[c+1]; c += 2
    osz, lsz, bsz = a >> 4, a & 15, b >> 4
    isz = (b & 15) if ver in (1, 2) else 0
    def rd(n):
        nonlocal c
        if n == 0: return 0
        v = int.from_bytes(buf[c:c+n], 'big'); c += n; return v
    cnt = rd(2) if ver < 2 else rd(4)
    loc = {}
    for _ in range(cnt):
        iid = rd(2) if ver < 2 else rd(4)
        cm = (rd(2) & 15) if ver in (1, 2) else 0
        rd(2)  # data ref
        base = rd(bsz)
        ext = []
        for _ in range(rd(2)):
            if ver in (1, 2) and isz: rd(isz)
            ext.append((base + rd(osz), rd(lsz)))
        src_buf = idat if cm == 1 else buf
        loc[iid] = b''.join(src_buf[o:o+l] for o, l in ext)
    # properties
    _, c, e = find(buf, mc, me, 'iprp')
    _, pc, pe = find(buf, c, e, 'ipco')
    props = [(t, buf[cc:ee]) for t, s, cc, ee in boxes(buf, pc, pe)]
    _, ac, ae = find(buf, c, e, 'ipma')
    ver, flags = buf[ac], int.from_bytes(buf[ac+1:ac+4], 'big'); q = ac + 4
    assoc = {}
    n = struct.unpack('>I', buf[q:q+4])[0]; q += 4
    for _ in range(n):
        if ver < 1: iid = struct.unpack('>H', buf[q:q+2])[0]; q += 2
        else: iid = struct.unpack('>I', buf[q:q+4])[0]; q += 4
        k = buf[q]; q += 1; lst = []
        for _ in range(k):
            if flags & 1: v = struct.unpack('>H', buf[q:q+2])[0] & 0x7fff; q += 2
            else: v = buf[q] & 0x7f; q += 1
            if v: lst.append(props[v-1])
        assoc[iid] = lst
    # references
    refs = {}
    r = find(buf, mc, me, 'iref')
    if r:
        _, c, e = r; ver = buf[c]; c += 4
        for t, s, cc, ee in boxes(buf, c, e):
            fr = struct.unpack('>H', buf[cc:cc+2])[0] if ver == 0 else struct.unpack('>I', buf[cc:cc+4])[0]
            cc += 2 if ver == 0 else 4
            k = struct.unpack('>H', buf[cc:cc+2])[0]; cc += 2
            to = []
            for _ in range(k):
                to.append(struct.unpack('>H', buf[cc:cc+2])[0] if ver == 0 else struct.unpack('>I', buf[cc:cc+4])[0]); cc += 2 if ver == 0 else 4
            refs.setdefault((t, fr), []).extend(to)

    def hvcc_nals(p):
        # p: hvcC payload
        out = b''; q = 22; na = p[q]; q += 1
        for _ in range(na):
            q += 1; nn = struct.unpack('>H', p[q:q+2])[0]; q += 2
            for _ in range(nn):
                l = struct.unpack('>H', p[q:q+2])[0]; q += 2
                out += b'\x00\x00\x00\x01' + p[q:q+l]; q += l
        return out

    def decode(iid, name):
        hv = [p for t, p in assoc[iid] if t == 'hvcC'][0]
        data = loc[iid]; annexb = hvcc_nals(hv); q = 0
        while q < len(data):
            l = struct.unpack('>I', data[q:q+4])[0]; q += 4
            annexb += b'\x00\x00\x00\x01' + data[q:q+l]; q += l
        hp = os.path.join(tmp, name + '.hevc'); pp = os.path.join(tmp, name + '.png')
        open(hp, 'wb').write(annexb)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'hevc', '-i', hp, '-frames:v', '1', pp], check=True)
        return Image.open(pp).convert('RGB')

    if types[primary] == 'grid':
        g = loc[primary]; flags = g[1]
        rows, cols = g[2] + 1, g[3] + 1
        if flags & 1: W, H = struct.unpack('>II', g[4:12])
        else: W, H = struct.unpack('>HH', g[4:8])
        tiles = refs[('dimg', primary)]
        first = decode(tiles[0], 't0'); tw, th = first.size
        canvas = Image.new('RGB', (cols * tw, rows * th))
        for i, tid in enumerate(tiles):
            im = first if i == 0 else decode(tid, 't%d' % i)
            canvas.paste(im, ((i % cols) * tw, (i // cols) * th))
        img = canvas.crop((0, 0, W, H))
    else:
        img = decode(primary, 'single')
    for t, p in assoc[primary]:
        if t == 'irot':
            img = img.rotate(90 * (p[0] & 3), expand=True)
        if t == 'imir':
            img = img.transpose(Image.FLIP_TOP_BOTTOM if (p[0] & 1) == 0 else Image.FLIP_LEFT_RIGHT)
    img.save(dst, quality=92)
    print(os.path.basename(dst), img.size)

main(*sys.argv[1:4])
