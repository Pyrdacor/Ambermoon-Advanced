"""Finds the patches of the WHDLoad slave (ambermoon.asm) for releases of Ambermoon and Ambermoon Advanced.

    python patches.py OUT RELEASE...

RELEASE is the folder of an extracted release (the loader "Ambermoon" and the folder Amberfiles). The slave knows the
programs by the sum of the sizes of their hunks (LSPATCH) and the loader by the CRC16 of its first 300 bytes. Every
version of Ambermoon Advanced has another AM2_CPU: its two patch points are found by their bytes, and the patch lists
are written to OUT/patches_table.i and OUT/patches_lists.i, which ambermoon.asm includes. The loader and the other
programs (intro, extro, fantasy intro) must be known to the slave already, otherwise the script fails: then the slave
needs new patches by hand.
"""
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

# the patch points of AM2_CPU: (name, bytes, offset of the patch from the bytes, patch)
CPU_PATCHES = [
    # bne.s .vbr / sub.l a0,a0 / bra.s .done / .vbr: movec vbr,a0 -> the bne becomes a nop: the vbr is 0
    ('vbr', '660491c860044e7a8801', 0, 'PL_W\t$%x,$4e71\t;skip getting vbr'),
    # jsr _LVOAllocMem(a6) / move.l (a7)+,a6 / cmp.l #$1400,d0 -> the size of the buffers of the filesystem handler
    ('iocache', '4eaeff282c5fb0bc00001400', 8, 'PL_AL\t$%x,IOCACHE\t;don\'t allocate the buffers for IOCACHE'),
]


def crc16(data):
    """CRC-16/ARC, as resload_CRC16"""
    crc = 0
    for b in data:
        crc ^= b
        for _ in range(8):
            crc = (crc >> 1) ^ 0xa001 if crc & 1 else crc >> 1
    return crc


def hunks(path):
    """The hunks of an Amiga executable: list of (size in memory, data)"""
    d = open(path, 'rb').read()
    u = lambda p: struct.unpack_from('>I', d, p)[0]
    if u(0) != 0x3f3:
        raise ValueError('%s is no Amiga executable' % path)
    p = 4
    while u(p):                                         # resident libraries (none)
        p += 4 + u(p) * 4
    first, last = u(p + 8), u(p + 12)
    p += 16
    sizes = [(u(p + 4 * i) & 0x3fffffff) * 4 for i in range(last - first + 1)]
    p += 4 * len(sizes)
    out = []
    while p < len(d):
        t = u(p) & 0x3fffffff
        p += 4
        if t in (0x3e9, 0x3ea):                         # CODE, DATA
            n = u(p) * 4
            out.append(d[p + 4:p + 4 + n])
            p += 4 + n
        elif t == 0x3eb:                                # BSS
            out.append(b'')
            p += 4
        elif t == 0x3ec:                                # RELOC32
            while u(p):
                p += 8 + u(p) * 4
            p += 4
        elif t == 0x3f0:                                # SYMBOL
            while u(p):
                p += 8 + (u(p) & 0xffffff) * 4
            p += 4
        elif t == 0x3f1:                                # DEBUG
            p += 4 + u(p) * 4
        elif t == 0x3f2:                                # END
            pass
        else:
            raise ValueError('%s: unknown hunk type $%x' % (path, t))
    if len(out) != len(sizes):
        raise ValueError('%s: %d hunks, %d in the header' % (path, len(out), len(sizes)))
    return [(s, data) for s, data in zip(sizes, out)]


def known(asm):
    """the loader CRCs and the hunk sums of the programs (name -> set) that the slave knows"""
    s = open(asm, encoding='latin-1').read()
    crcs = {int(x, 16) for x in re.findall(r'cmp\.w\s+#\$([0-9a-fA-F]{4}),d0', s)}
    sums = {}
    for n, name in re.findall(r'^\s+LSPATCH\s+(\d+),\.n_(\w+),', s, re.M):
        sums.setdefault(name, set()).add(int(n))
    return crcs, sums


def find_cpu_patches(flat, path):
    out = []
    for name, pattern, delta, line in CPU_PATCHES:
        b = bytes.fromhex(pattern)
        hits = []
        i = flat.find(b)
        while i >= 0:
            hits.append(i)
            i = flat.find(b, i + 1)
        if len(hits) != 1:
            raise SystemExit('%s: the patch point "%s" is found %d times (1 expected)' % (path, name, len(hits)))
        out.append(line % (hits[0] + delta))
    return out


def main():
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    out_dir, releases = sys.argv[1], sys.argv[2:]
    crcs, sums = known(os.path.join(HERE, 'ambermoon.asm'))
    generated = {}                                      # hunk sum of AM2_CPU -> (patch lines, releases)
    for release in releases:
        loader = os.path.join(release, 'Ambermoon')
        crc = crc16(open(loader, 'rb').read(300))
        if crc not in crcs:
            raise SystemExit('%s: the slave does not know the loader (CRC16 $%04x)' % (loader, crc))
        print('%s: loader CRC16 $%04x known' % (release, crc))
        for program in ('AM2_CPU', 'AM2_BLIT', 'Ambermoon_intro', 'Ambermoon_extro', 'Fantasy_intro'):
            path = os.path.join(release, 'Amberfiles', program)
            if not os.path.exists(path):
                continue
            h = hunks(path)
            total = sum(s for s, _ in h)
            name = program.lower().replace('ambermoon_', '').replace('fantasy_intro', 'fantasy')
            if total in sums.get(name, ()):
                print('  %s: %d known' % (program, total))
            elif program == 'AM2_CPU':
                flat = b''.join(data.ljust(s, b'\0') for s, data in h)
                lines = find_cpu_patches(flat, path)
                if total in generated and generated[total][0] != lines:
                    raise SystemExit('%s: other patches for the same hunk sum %d' % (path, total))
                generated.setdefault(total, (lines, []))[1].append(os.path.basename(os.path.normpath(release)))
                print('  %s: %d found: %s' % (program, total, '; '.join(l.split('\t')[0] + ' ' + l.split('\t')[1]
                                                                          for l in lines)))
            else:
                raise SystemExit('%s: the slave does not know this version (hunk sum %d), it needs patches'
                                 % (path, total))
    os.makedirs(out_dir, exist_ok=True)
    head = ';generated by whdload/patches.py, do not change\n'
    with open(os.path.join(out_dir, 'patches_table.i'), 'w', newline='\n') as f:
        f.write(head)
        for i, (total, (lines, names)) in enumerate(sorted(generated.items())):
            f.write('\t\tLSPATCH\t%d,.n_am2_cpu,_pgen%d_am2_cpu_x\t;%s\n' % (total, i, ', '.join(names)))
    with open(os.path.join(out_dir, 'patches_lists.i'), 'w', newline='\n') as f:
        f.write(head)
        for i, (total, (lines, names)) in enumerate(sorted(generated.items())):
            f.write('\n_pgen%d_am2_cpu_x\tPL_START\n' % i)
            for line in lines:
                f.write('\t\t%s\n' % line)
            f.write('\t\tPL_END\n')


if __name__ == '__main__':
    main()
