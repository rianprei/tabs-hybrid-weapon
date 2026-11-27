#!/usr/bin/env python3.11
# SOMENTE LEITURA — procura IDs de Boxer's Glove / Ice Giant Punch no datapack.
import UnityPy, time, sys, re, gc

paths = [
  '/data/data/com.termux/files/home/tabs-work/decoded_v9/assets/bin/Data/datapack.unity3d',
]
keys = re.compile(r'boxer|icegiant|giantpunch|punch|glove', re.I)
t0 = time.time()
hits = []
count = 0
for path in paths:
    print('ABRINDO', path, flush=True)
    env = UnityPy.load(path)
    print('ABERTO %.1fs' % (time.time()-t0), flush=True)
    objs = list(env.objects)
    print('objects', len(objs), flush=True)
    for obj in objs:
        count += 1
        try:
            t = obj.type.name
        except Exception:
            continue
        if t not in ('MonoBehaviour','TextAsset','GameObject','Transform'):
            continue
        try:
            d = obj.read()
        except Exception:
            continue
        # nome
        name = ''
        for attr in ('m_Name','m_name','name'):
            name = getattr(d, attr, '') or ''
            if name: break
        if not name or not keys.search(str(name)):
            continue
        # valores brutos: procurar tudo que pareca ID/guid
        raw = {}
        for attr in ('m_guid','m_ID','m_modID','GUID','m_id','m_name'):
            v = getattr(d, attr, None)
            if v is not None:
                if isinstance(v, (int, str)):
                    raw[attr] = v
                elif hasattr(v, 'm_ID'):
                    raw[attr+'.m_modID'] = getattr(v,'m_modID',None)
                    raw[attr+'.m_ID'] = getattr(v,'m_ID',None)
                else:
                    raw[attr] = str(v)[:80]
        # dump de tipos util
        print('HIT', obj.path_id, t, repr(name)[:100], raw, flush=True)
        hits.append((obj.path_id, t, name, raw))
        if len(hits) >= 200: break
    del env, objs; gc.collect()
    if len(hits) >= 200: break

print('TOTAL HITS', len(hits), 'OBJ LIDOS', count, 'TEMPO %.1fs' % (time.time()-t0), flush=True)
