#!/usr/bin/env python3.11
# SOMENTE LEITURA — localiza strings no datapack via mmap (baixa memoria).
import mmap, re, struct, sys

path = '/data/data/com.termux/files/home/tabs-work/decoded_v9/assets/bin/Data/datapack.unity3d'
pats = [b'Boxer', b'boxer', b'IceGiant', b'Ice Giant', b'GiantPunch', b'Glove', b'Move_IceGiant', b'Punch']

f = open(path, 'rb')
mm = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
print('mmap ok, size', len(mm), flush=True)

for pat in pats:
    print('\n=== PAT', pat, '===', flush=True)
    off = 0
    n = 0
    while n < 40:
        i = mm.find(pat, off)
        if i < 0: break
        # contexto: 96 bytes antes, 96 depois
        lo = max(0, i-96); hi = min(len(mm), i+len(pat)+96)
        chunk = mm[lo:hi]
        # imprime strings legíveis no contexto
        readable = re.findall(rb'[ -~]{4,}', chunk)
        ctx = b' | '.join(readable)
        print('off=%d ctx=%s' % (i, ctx.decode('ascii','replace')[:300]), flush=True)
        n += 1
        off = i + 1
    print('total', n, flush=True)

mm.close(); f.close()
print('DONE', flush=True)
