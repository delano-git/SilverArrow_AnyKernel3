#!/usr/bin/env python3
"""Check a kernel's symbol CRCs against modules or a saved reference list.

  kmi_check.py dump <out.txt> <module dir>...   save the kernel symbols the
                                                 modules import, with CRCs
  kmi_check.py check <vmlinux.symvers> <ref.txt>  fail if any CRC differs, a
                                                 symbol is not exported, or a
                                                 module clashes with the kernel

dump also writes <out>.modules: each module and the symbols it exports. check
needs it, and modules.builtin next to vmlinux.symvers. A module clashes when
the kernel has its driver built in: it then fails to load on that ROM.
"""
import os, struct, sys

def sections(path):
    b = open(path, 'rb').read()
    shoff, = struct.unpack_from('<Q', b, 0x28)
    shentsize, shnum, shstrndx = struct.unpack_from('<HHH', b, 0x3a)
    hdrs = [struct.unpack_from('<IIQQQQIIQQ', b, shoff + i * shentsize) for i in range(shnum)]
    strtab = hdrs[shstrndx][4]
    out = {}
    for h in hdrs:
        name = b[strtab + h[0]:b.index(b'\0', strtab + h[0])].decode()
        out[name] = b[h[4]:h[4] + h[5]]
    return out

def dump(out, dirs):
    imports, exported, modules = {}, set(), {}
    for d in dirs:
        for root, _, files in os.walk(d):
            for f in files:
                if not f.endswith('.ko'):
                    continue
                s = sections(os.path.join(root, f))
                syms = {x.decode() for x in s.get('__ksymtab_strings', b'').split(b'\0') if x}
                exported |= syms
                modules.setdefault(f[:-3].replace('-', '_'), set()).update(syms)
                v = s.get('__versions', b'')
                for i in range(0, len(v), 64):
                    crc, = struct.unpack('<Q', v[i:i + 8])
                    imports[v[i + 8:i + 64].split(b'\0')[0].decode()] = crc & 0xffffffff
    with open(out, 'w') as fh:
        for name in sorted(n for n in imports if n not in exported):
            fh.write(f'0x{imports[name]:08x}\t{name}\n')
    with open(os.path.splitext(out)[0] + '.modules', 'w') as fh:
        for name in sorted(modules):
            fh.write(f'{name}\t{" ".join(sorted(modules[name]))}\n')
    print(f'{out}: {len([n for n in imports if n not in exported])} kernel symbols')

def clashes(symvers, ref, vmlinux):
    with open(os.path.join(os.path.dirname(symvers), 'modules.builtin')) as fh:
        builtin = {os.path.basename(line.strip())[:-3].replace('-', '_') for line in fh}
    count = 0
    for line in open(os.path.splitext(ref)[0] + '.modules'):
        name, syms = line.rstrip('\n').split('\t')
        dup = sorted(vmlinux.intersection(syms.split()))
        if name in builtin or dup:
            count += 1
            print(f'  clash: {name} ({"built in" if name in builtin else "exports " + dup[0]})')
    return count

def check(symvers, ref):
    have, vmlinux = {}, set()
    for line in open(symvers):
        p = line.split('\t')
        have[p[1]] = int(p[0], 16) & 0xffffffff
        if p[2] == 'vmlinux':
            vmlinux.add(p[1])
    bad = missing = total = 0
    for line in open(ref):
        crc, name = line.split()
        total += 1
        if name not in have:
            missing += 1
            print(f'  missing: {name}')
        elif have[name] != int(crc, 16):
            bad += 1
            print(f'  crc changed: {name}')
    clash = clashes(symvers, ref, vmlinux)
    print(f'{os.path.basename(ref)}: {total} symbols, {bad} changed, {missing} missing, {clash} modules clash')
    return bad + missing + clash == 0

if __name__ == '__main__':
    if len(sys.argv) >= 4 and sys.argv[1] == 'dump':
        dump(sys.argv[2], sys.argv[3:])
    elif len(sys.argv) == 4 and sys.argv[1] == 'check':
        sys.exit(0 if check(sys.argv[2], sys.argv[3]) else 1)
    else:
        sys.exit(__doc__)
