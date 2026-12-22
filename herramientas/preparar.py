"""Prepara los modelos del generador a partir de BodyParts3D 4.0.
python3 preparar.py <carpeta con partof_BP3D_4.0_obj_99.zip y listas> <carpeta de salida>
Por estructura: une vértices, subdivide (Loop) las mallas gruesas,
centra en XY, base en Z=0 y escribe .bin: uint32 nv, uint32 nt, float32 v[nv*3], uint32 t[nt*3].
catalogo.json: lista con nombres, grupo y medidas."""
import sys, os, re, zipfile, struct, collections, json

BASE, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)

CAT = [
 ('Cráneo y columna', [
  ('FMA52748', 'mandibula', 'Mandíbula', 'Mandibula'),
  ('FMA12519', 'atlas', 'Atlas (C1)', 'Atlas'),
  ('FMA12520', 'axis', 'Axis (C2)', 'Axis'),
  ('FMA12523', 'vertebra-c5', 'Vértebra cervical C5', 'Vertebra cervicalis V'),
  ('FMA9945', 'vertebra-t6', 'Vértebra torácica T6', 'Vertebra thoracica VI'),
  ('FMA13074', 'vertebra-l3', 'Vértebra lumbar L3', 'Vertebra lumbalis III'),
  ('FMA16202', 'sacro', 'Sacro', 'Os sacrum')]),
 ('Tórax y hombro', [
  ('FMA8175', 'costilla-6', 'Sexta costilla derecha', 'Costa VI dextra'),
  ('FMA13322', 'clavicula', 'Clavícula derecha', 'Clavicula dextra'),
  ('FMA13395', 'escapula', 'Escápula derecha', 'Scapula dextra')]),
 ('Miembro superior', [
  ('FMA23130', 'humero', 'Húmero derecho', 'Humerus dexter'),
  ('FMA23464', 'radio', 'Radio derecho', 'Radius dexter'),
  ('FMA23467', 'cubito', 'Cúbito derecho', 'Ulna dextra')]),
 ('Pelvis y miembro inferior', [
  ('FMA16586', 'coxal', 'Hueso coxal derecho', 'Os coxae dextrum'),
  ('FMA24474', 'femur', 'Fémur derecho', 'Femur dextrum'),
  ('FMA24486', 'rotula', 'Rótula derecha', 'Patella dextra'),
  ('FMA24477', 'tibia', 'Tibia derecha', 'Tibia dextra'),
  ('FMA24480', 'perone', 'Peroné derecho', 'Fibula dextra')]),
 ('Órganos', [
  ('FMA7204', 'rinon', 'Riñón derecho', 'Ren dexter'),
  ('FMA7148', 'estomago', 'Estómago', 'Gaster'),
  ('FMA67944', 'cerebelo', 'Cerebelo', 'Cerebellum')]),
]
# Estructuras de muchas piezas: se guardan por elementos y el navegador las une (Manifold)
PARTES = [
 ('Órganos', 'FMA7088', 'corazon', 'Corazón', 'Cor'),
 ('Órganos', 'FMA50801', 'encefalo', 'Encéfalo', 'Encephalon'),
 ('Órganos', 'FMA7197', 'higado', 'Hígado', 'Hepar'),
 ('Cráneo y columna', 'FMA46565', 'craneo', 'Cráneo (sin mandíbula)', 'Cranium'),
 ('Tórax y hombro', 'FMA7485', 'esternon', 'Esternón', 'Sternum'),
 ('Tórax y hombro', 'FMA7480', 'caja-toracica', 'Caja torácica', 'Cavea thoracis'),
 ('Miembro superior', 'FMA9713', 'mano', 'Mano derecha (huesos)', 'Manus dextra'),
 ('Pelvis y miembro inferior', 'FMA16580', 'pelvis', 'Pelvis ósea', 'Pelvis ossea'),
 ('Pelvis y miembro inferior', 'FMA11343', 'pie', 'Pie derecho (huesos)', 'Pes dexter'),
]

elems = collections.defaultdict(list)
for line in open(os.path.join(BASE, 'partof_element_parts.txt'), encoding='utf-8'):
    p = line.rstrip('\n').split('\t')
    if len(p) == 3 and p[0].startswith('FMA'):
        elems[p[0]].append(p[2])
z = zipfile.ZipFile(os.path.join(BASE, 'partof_BP3D_4.0_obj_99.zip'))


def leer_obj(ids):
    V, F = [], []
    for i in ids:
        off = len(V)
        for raw in z.read('partof_BP3D_4.0_obj_99/%s.obj' % i).decode('utf-8', 'replace').splitlines():
            if raw.startswith('v '):
                V.append(tuple(float(t) for t in raw.split()[1:4]))
            elif raw.startswith('f '):
                idx = [int(t.split('/')[0]) - 1 + off for t in raw.split()[1:]]
                for k in range(1, len(idx) - 1):
                    F.append((idx[0], idx[k], idx[k + 1]))
    # unir vértices
    key, remap, VV = {}, [], []
    for p in V:
        k = (round(p[0], 4), round(p[1], 4), round(p[2], 4))
        if k not in key:
            key[k] = len(VV); VV.append(p)
        remap.append(key[k])
    FF = [(remap[a], remap[b], remap[c]) for a, b, c in F]
    FF = [t for t in FF if len(set(t)) == 3]
    return VV, FF


def loop(V, F):
    """Una subdivisión de Loop para una malla cerrada y variedad."""
    edge_mid, opp = {}, collections.defaultdict(list)
    for a, b, c in F:
        for u, w, o in ((a, b, c), (b, c, a), (c, a, b)):
            opp[(min(u, w), max(u, w))].append(o)
    nb = collections.defaultdict(set)
    for (u, w) in opp:
        nb[u].add(w); nb[w].add(u)
    NV = []
    for i, p in enumerate(V):
        n = len(nb[i])
        if n < 3:
            NV.append(p); continue
        beta = 3 / 16 if n == 3 else 3 / (8 * n)
        s = [sum(V[j][k] for j in nb[i]) for k in range(3)]
        NV.append(tuple((1 - n * beta) * p[k] + beta * s[k] for k in range(3)))
    for e, os_ in opp.items():
        u, w = e
        if len(os_) == 2:
            m = tuple(3 / 8 * (V[u][k] + V[w][k]) + 1 / 8 * (V[os_[0]][k] + V[os_[1]][k]) for k in range(3))
        else:
            m = tuple((V[u][k] + V[w][k]) / 2 for k in range(3))
        edge_mid[e] = len(NV); NV.append(m)
    NF = []
    for a, b, c in F:
        ab, bc, ca = (edge_mid[(min(x, y), max(x, y))] for x, y in ((a, b), (b, c), (c, a)))
        NF += [(a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca)]
    return NV, NF


def revisar(F):
    c=collections.Counter()
    for a,b,d in F:
        for u,w in ((a,b),(b,d),(d,a)): c[(min(u,w),max(u,w))]+=1
    return sum(1 for v in c.values() if v==1), sum(1 for v in c.values() if v>2)

def separar_vertices(V, F):
    """Repara aristas no múltiples: cada vértice se duplica por cada abanico de caras
    conectado a través de aristas normales (exactamente 2 caras)."""
    c=collections.Counter()
    for a,b,d in F:
        for u,w in ((a,b),(b,d),(d,a)): c[(min(u,w),max(u,w))]+=1
    inc=collections.defaultdict(list)
    for i,t in enumerate(F):
        for v in t: inc[v].append(i)
    V=list(V); F=[list(t) for t in F]
    for v,caras in list(inc.items()):
        if len(caras)<2: continue
        par={x:x for x in caras}
        def raiz(x):
            while par[x]!=x: par[x]=par[par[x]]; x=par[x]
            return x
        por_arista=collections.defaultdict(list)
        for i in caras:
            for w in F[i]:
                if w!=v: por_arista[w].append(i)
        for w,l in por_arista.items():
            if len(l)==2 and c[(min(v,w),max(v,w))]==2: par[raiz(l[0])]=raiz(l[1])
        grupos=collections.defaultdict(list)
        for i in caras: grupos[raiz(i)].append(i)
        for g in list(grupos.values())[1:]:
            nv=len(V); V.append(V[v])
            for i in g: F[i]=[nv if x==v else x for x in F[i]]
    return V,[tuple(t) for t in F]

cat = []
for grupo, items in CAT:
    g = {'grupo': grupo, 'items': []}
    for fma, slug, es, la in items:
        V, F = leer_obj(elems[fma])
        t0 = len(F)
        while len(F) < 12000:
            V, F = loop(V, F)
        xs, ys, zs = zip(*V)
        cx, cy, z0 = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, min(zs)
        V = [(x - cx, y - cy, zz - z0) for x, y, zz in V]
        with open(os.path.join(OUT, slug + '.bin'), 'wb') as h:
            h.write(struct.pack('<II', len(V), len(F)))
            h.write(struct.pack('<%df' % (3 * len(V)), *[c for p in V for c in p]))
            h.write(struct.pack('<%dI' % (3 * len(F)), *[c for t in F for c in t]))
        dims = [round(max(a) - min(a), 1) for a in zip(*V)]
        g['items'].append({'slug': slug, 'es': es, 'la': la, 'fma': fma, 'dim': dims, 'tri': len(F)})
        print(slug, t0, '->', len(F), dims, flush=True)
    cat.append(g)
# Solo huesos en el cráneo: BodyParts3D incluye ojos, glándulas lagrimales, hioides y mandíbula en «cranium»
SOLO = {'craneo': re.compile(r'(frontal|parietal|temporal|occipital|sphenoid|ethmoid|vomer|zygomatic|maxilla|palatine|nasal bone|lacrimal bone|nasal concha)')}
nombre_fj = {}
for c, l in elems.items():
    for f in l:
        if f not in nombre_fj or len(l) < len(elems[nombre_fj[f]]): nombre_fj[f] = c
nombre_c = {}
for line in open(os.path.join(BASE, 'partof_element_parts.txt'), encoding='utf-8'):
    q = line.rstrip('\n').split('\t')
    if len(q) == 3: nombre_c[q[0]] = q[1]
for grupo, fma, slug, es, la in PARTES:
    piezas=[]; malas=0
    for fj in elems[fma]:
        if slug in SOLO and not SOLO[slug].search(nombre_c[nombre_fj[fj]]): continue
        V, F = leer_obj([fj])
        ab, nm = revisar(F)
        if ab or nm:   # intento de reparación: quitar triángulos repetidos (mismos tres vértices)
            # pares del mismo triángulo con orientación opuesta (aletas de volumen cero): se quitan los dos
            cuenta=collections.Counter(tuple(sorted(t)) for t in F)
            G=[t for t in F if cuenta[tuple(sorted(t))]==1]
            if revisar(G)==(0,0): print('  reparado', fj, nombre_c[nombre_fj[fj]], len(F)-len(G), 'triángulos de aletas quitados'); F=G; ab=nm=0
        if ab or nm:
            V2,G=separar_vertices(V,F)
            if revisar(G)==(0,0): print('  reparado', fj, nombre_c[nombre_fj[fj]], len(V2)-len(V), 'vértices separados'); V,F=V2,G; ab=nm=0
        if ab or nm: malas+=1; print('  descartado', fj, nombre_c[nombre_fj[fj]], ab, nm); continue
        if slug in ('mano','pie'):
            while len(F) < 1500: V, F = loop(V, F)   # huesos pequeños de mano y pie: suavizado
        piezas.append((V, F))
    xs=[p[0] for V,_ in piezas for p in V]; ys=[p[1] for V,_ in piezas for p in V]; zs=[p[2] for V,_ in piezas for p in V]
    cx,cy,z0=(min(xs)+max(xs))/2,(min(ys)+max(ys))/2,min(zs)
    with open(os.path.join(OUT, slug + '.partes.bin'), 'wb') as h:
        h.write(struct.pack('<I', len(piezas)))
        for V,F in piezas:
            h.write(struct.pack('<II', len(V), len(F)))
            h.write(struct.pack('<%df' % (3*len(V)), *[c for p in V for c in (p[0]-cx,p[1]-cy,p[2]-z0)]))
            h.write(struct.pack('<%dI' % (3*len(F)), *[c for t in F for c in t]))
    dims=[round(max(a)-min(a),1) for a in (xs,ys,zs)]; tri=sum(len(F) for _,F in piezas)
    g=next(x for x in cat if x['grupo']==grupo)
    g['items'].append({'slug':slug,'es':es,'la':la,'fma':fma,'dim':dims,'tri':tri,'partes':len(piezas)})
    print(slug, len(piezas), 'piezas', tri, 'tri', dims, 'descartadas', malas, flush=True)

json.dump(cat, open(os.path.join(OUT, 'catalogo.json'), 'w'), ensure_ascii=False, indent=1)
