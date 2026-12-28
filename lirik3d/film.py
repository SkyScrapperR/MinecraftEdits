"""Film: daftar adegan, bahan bersama, sambungan antar adegan, dan render lewat Blender (bpy, mesin Cycles)."""
import bpy, math, os, sys, time, json, inspect, hashlib, subprocess, shutil, numpy as np, addon_utils
from mathutils import Vector, Matrix
from .blok import Atlas, KOL, hex3
from .dunia import NT, lin, Adegan, nilai, _bezier
MUTU = {'intip': (270, 3, 2), 'coba': (360, 4, 2), 'cepat': (540, 6, 1), 'jadi': (810, 8, 1), 'terbaik': (1080, 12, 1)}     # lebar 9:16, sampel, lompat bingkai
RASIO = {'9:16': (9, 16), '4:5': (4, 5), '1:1': (1, 1), '16:9': (16, 9)}
class Film:
    def __init__(s, judul, rasio='9:16', fps=24, warna=1.08, kontras='AgX - Medium High Contrast', nada=None, suara=None, hentak=.6):
        s.judul, s.rasio, s.fps, s.warna, s.kontras, s.daftar, s.nada = judul, RASIO[rasio], fps, warna, kontras, [], nada or {}
        s.hentak = hentak; s.peta = None; s.sidik_peta = ''
        if suara:                                       # sound pengguna: peta dibuat oleh `buat.py dengar`
            p = os.path.join(os.path.dirname(os.path.abspath(inspect.stack()[1].filename)), suara)
            if not os.path.exists(p + '.peta.json'): raise SystemExit(f'Sound ini belum didengarkan. Jalankan dulu: python buat.py dengar "{suara}"')
            t = open(p + '.peta.json', encoding='utf8').read(); s.peta = json.loads(t); s.sidik_peta = hashlib.sha1(t.encode()).hexdigest()[:8] + str(hentak); s.nada = dict(berkas=suara, mulai=s.peta['mulai'])
    def adegan(s, detik=None):
        i = len(s.daftar)
        if detik is None:
            if not s.peta: raise SystemExit('Isi lama adegan, misalnya @film.adegan(5), atau pakai Film(..., suara=...)')
            if i >= len(s.peta['adegan']): raise SystemExit(f"Peta sound hanya punya {len(s.peta['adegan'])} adegan. Ulangi dengar dengan --adegan {i+1}, atau kurangi adegan.")
            detik = s.peta['adegan'][i]['detik']
        def bungkus(f): s.daftar.append((f.__name__, detik, f)); return f
        return bungkus
    @property
    def total(s): return sum(int(round(d * s.fps)) for _, d, _ in s.daftar)
    # ----- alat kecil
    def kurva(s, blokdata, jalur, idx, x, y, tunggal=False):
        ad = blokdata.animation_data or blokdata.animation_data_create()
        if not ad.action: ad.action = bpy.data.actions.new('gerak')
        try: f = ad.action.fcurve_ensure_for_datablock(blokdata, jalur, index=idx)
        except AttributeError: f = ad.action.fcurves.find(jalur, index=idx) or ad.action.fcurves.new(jalur, index=idx)
        k = f.keyframe_points; k.clear() if hasattr(k, 'clear') else None; k.add(len(x)); a = np.empty(len(x) * 2, 'f'); a[::2] = x; a[1::2] = y; k.foreach_set('co', a); k.foreach_set('interpolation', [1] * len(x)); f.update()
    def tutup_bahan(s, t, warna_bsdf):
        g = t.n('ShaderNodeGroup'); g.node_tree = s.gkabut; t.t.links.new(warna_bsdf, g.inputs[0]); o = t.n('ShaderNodeOutputMaterial'); t.t.links.new(g.outputs[0], o.inputs[0])
    def _grupkabut(s):
        g = bpy.data.node_groups.new('kabut', 'ShaderNodeTree'); g.interface.new_socket('A', in_out='INPUT', socket_type='NodeSocketShader'); g.interface.new_socket('B', in_out='OUTPUT', socket_type='NodeSocketShader')
        t = NT(g); i = t.n('NodeGroupInput'); o = t.n('NodeGroupOutput'); p = t.n('ShaderNodeValue', name='padat'); c = t.n('ShaderNodeRGB', name='warna'); u = t.n('ShaderNodeValue', name='tutup'); w = t.n('ShaderNodeRGB', name='warnatutup')
        cam = t.n('ShaderNodeCameraData'); lp = t.n('ShaderNodeLightPath'); sn = t.n('ShaderNodeCombineXYZ', name='surya'); ws = t.n('ShaderNodeRGB', name='warnasurya'); hb = t.n('ShaderNodeValue', name='hambur'); hb.outputs[0].default_value = 0.; pd = t.n('ShaderNodeVectorMath', {0: t.n('ShaderNodeNewGeometry').outputs['Incoming'], 1: sn.outputs[0]}, operation='DOT_PRODUCT').outputs['Value']; pd = t.m('MULTIPLY', pd, -1.); gs = t.m('MULTIPLY', t.m('POWER', t.m('MAXIMUM', pd, 0.), 7.), hb.outputs[0]); wk = t.mix(1., c.outputs[0], t.mix(gs, (0, 0, 0, 1), ws.outputs[0]), 'ADD'); jauh = t.m('SUBTRACT', 1., t.m('EXPONENT', t.m('MULTIPLY', t.m('MULTIPLY', t.m('MULTIPLY', cam.outputs['View Distance'], p.outputs[0]), t.m('ADD', 1., t.m('MULTIPLY', gs, .8))), -1.)))
        def cam_mix(f, a, col):
            e = t.n('ShaderNodeEmission', {0: col}); m = t.n('ShaderNodeMixShader', {0: t.m('MULTIPLY', f, lp.outputs[0])}); g.links.new(a, m.inputs[1]); g.links.new(e.outputs[0], m.inputs[2]); return m.outputs[0]
        g.links.new(cam_mix(u.outputs[0], cam_mix(jauh, i.outputs[0], wk), w.outputs[0]), o.inputs[0]); u.outputs[0].default_value = 0.; s.gkabut = g
    def _bahan(s):
        m = s.bahan = bpy.data.materials.new('balok'); t = NT(m.node_tree); s.imA = bpy.data.images.new('atlas', s.atlas.p, s.atlas.p); s.imN = bpy.data.images.new('nyala', s.atlas.p, s.atlas.p, float_buffer=True, is_data=True)
        def tex(uv, im): return t.n('ShaderNodeTexImage', {0: t.n('ShaderNodeUVMap', uv_map=uv).outputs[0]}, image=im, interpolation='Closest').outputs[0]
        oi = t.n('ShaderNodeObjectInfo'); sc = t.n('ShaderNodeSeparateColor', {0: oi.outputs['Color']}); at = lambda n: t.n('ShaderNodeAttribute', attribute_name=n).outputs['Fac']; f = t.m('GREATER_THAN', sc.outputs[1], at('sapu'))
        warna = t.mix(1., t.mix(f, tex('uva', s.imA), tex('uvb', s.imA)), t.n('ShaderNodeCombineColor', {0: at('corak'), 1: at('corak'), 2: at('corak')}).outputs[0], 'MULTIPLY'); ny = t.mix(f, tex('uva', s.imN), tex('uvb', s.imN))
        tepi = t.m('MULTIPLY', t.m('LESS_THAN', t.m('ABSOLUTE', t.m('SUBTRACT', sc.outputs[1], at('sapu'))), .9), t.m('MULTIPLY', t.m('GREATER_THAN', at('sapu'), 0.01), 1.6))
        em = t.m('ADD', t.m('ADD', t.m('MULTIPLY', ny, sc.outputs[0]), sc.outputs[2]), tepi); b = t.n('ShaderNodeBsdfPrincipled', {'Base Color': warna, 'Roughness': .88, 'Specular IOR Level': .12, 'Emission Color': warna, 'Emission Strength': em}); s.tutup_bahan(t, b.outputs[0])
    def _atlas(s):
        for im, a in ((s.imA, np.dstack([s.atlas.rgb / 255, np.ones(s.atlas.rgb.shape[:2])])), (s.imN, np.dstack([s.atlas.nyala] * 3 + [np.ones_like(s.atlas.nyala)]))): im.pixels.foreach_set(a.astype('f').ravel()); im.pack()
    def _dunia(s, d):
        a, b, t0, t1 = d._langit; w = bpy.data.worlds.new('langit'); s.sc.world = w; t = NT(w.node_tree); nt = w.node_tree; T = d.waktu; f = np.array([float(nilai([(t0, 0.), (t1, 1.)], x)) for x in T]) if a is not b else T * 0
        def nil(nama, va, vb):
            n = t.n('ShaderNodeValue', name=nama); v = va + (vb - va) * f
            if np.ptp(v) < 1e-6: n.outputs[0].default_value = float(v[0])
            else: s.kurva(nt, f'nodes["{n.name}"].outputs[0].default_value', 0, d.bingkai, v, True)
            return n.outputs[0]
        F = nil('ganti', 0., 1.); dr = t.n('ShaderNodeTexCoord').outputs['Generated']; dr = t.n('ShaderNodeVectorMath', {0: dr}, operation='NORMALIZE').outputs[0]; xyz = t.n('ShaderNodeSeparateXYZ', {0: dr}); z = xyz.outputs[2]; zc = t.m('MAXIMUM', z, 0.)
        col = t.mix(F, t.ramp(zc, a['warna']), t.ramp(zc, b['warna'])); am = t.n('ShaderNodeRGB'); am.outputs[0].default_value = lin(a['sinar'][0]); bm = t.n('ShaderNodeRGB'); bm.outputs[0].default_value = lin(b['sinar'][0]); sinar = t.mix(F, am.outputs[0], bm.outputs[0])
        el = np.radians(a['matahari'][0] + (b['matahari'][0] - a['matahari'][0]) * f); az = np.radians(a['matahari'][1] + (b['matahari'][1] - a['matahari'][1]) * f); arah = np.stack([np.sin(az) * np.cos(el), np.cos(az) * np.cos(el), np.sin(el)], 1); d.arah_matahari = arah
        S = t.n('ShaderNodeCombineXYZ')
        for i in range(3):
            if np.ptp(arah[:, i]) < 1e-6: S.inputs[i].default_value = arah[0, i]
            else: s.kurva(nt, f'nodes["{S.name}"].inputs[{i}].default_value', 0, d.bingkai, arah[:, i], True)
        dot = t.n('ShaderNodeVectorMath', {0: dr, 1: S.outputs[0]}, operation='DOT_PRODUCT').outputs['Value']
        sl = lambda q: q.get('silau', .55 if q['cakram'][0] else .12); silau = t.m('ADD', t.m('MULTIPLY', t.m('POWER', t.m('MAXIMUM', dot, 0.), 28.), nil('silau', sl(a), sl(b))), t.m('MULTIPLY', t.m('POWER', t.m('MAXIMUM', dot, 0.), 5.), nil('silau2', sl(a) * .35, sl(b) * .35))); col = t.mix(1., col, t.mix(silau, (0, 0, 0, 1), sinar), 'ADD')
        col0 = col
        # bintang
        vo = t.n('ShaderNodeTexVoronoi', {'Vector': dr, 'Scale': 95.}); st = t.m('LESS_THAN', vo.outputs['Distance'], t.m('MULTIPLY', t.n('ShaderNodeSeparateColor', {0: vo.outputs['Color']}).outputs[0], .085)); st = t.m('MULTIPLY', t.m('MULTIPLY', st, t.m('MULTIPLY', zc, 9., clamp=True)), nil('bintang', a['bintang'] * 3., b['bintang'] * 3.)); col = t.mix(1., col, t.n('ShaderNodeCombineColor', {0: st, 1: st, 2: st}).outputs[0], 'ADD')
        # awan
        pv = t.n('ShaderNodeCombineXYZ', {0: t.m('DIVIDE', xyz.outputs[0], t.m('ADD', zc, .16)), 1: t.m('DIVIDE', xyz.outputs[1], t.m('ADD', zc, .16)), 2: nil('awanlaju', 0., .0)}).outputs[0]
        aw = t.n('ShaderNodeValue'); s.kurva(nt, f'nodes["{aw.name}"].outputs[0].default_value', 0, d.bingkai, T * .03, True)
        def noi(v, sc=.95): return t.n('ShaderNodeTexNoise', {'Vector': v, 'W': aw.outputs[0], 'Scale': sc, 'Detail': 5., 'Roughness': .52}, noise_dimensions='4D').outputs[0]
        n1 = noi(pv); n2 = noi(t.n('ShaderNodeVectorMath', {0: pv, 1: t.n('ShaderNodeVectorMath', {0: S.outputs[0], 1: (.16, .16, 0)}, operation='MULTIPLY').outputs[0]}, operation='ADD').outputs[0]); amb = t.m('SUBTRACT', 1.02, nil('awan', a['awan'][0], b['awan'][0]))
        mask = t.m('MULTIPLY', t.m('MULTIPLY', t.m('SUBTRACT', n1, amb), 7., clamp=True), t.m('MULTIPLY', t.m('SUBTRACT', z, .02), 9., clamp=True)); mask = t.m('MULTIPLY', mask, .92)
        te = t.m('ADD', .45, t.m('MULTIPLY', t.m('SUBTRACT', n1, n2), 5.), clamp=True); g = t.mix(F, t.mix(te, lin(a['awan'][2]), lin(a['awan'][1])), t.mix(te, lin(b['awan'][2]), lin(b['awan'][1]))); col = t.mix(mask, col, g)
        # cakram matahari
        ck = nil('cakram', math.cos(a['cakram'][0] * 1.6) if a['cakram'][0] else 2., math.cos(b['cakram'][0] * 1.6) if b['cakram'][0] else 2.); dk = t.m('MULTIPLY', t.m('MULTIPLY', t.m('SUBTRACT', dot, ck), 900., clamp=True), t.m('SUBTRACT', 1., t.m('MULTIPLY', mask, .7))); lp = t.n('ShaderNodeLightPath')
        col = t.mix(1., col, t.mix(t.m('MULTIPLY', dk, 1.), (0, 0, 0, 1), t.mix(1., sinar, (5., 5., 5., 1), 'MULTIPLY')), 'ADD')
        # kabut penuh dan arah bawah
        kw, kp = d._kabut or a['kabut']; kb = d._kabut[0] if d._kabut else b['kabut'][0]; bawah = t.m('MULTIPLY', t.m('SUBTRACT', 0., z), 6., clamp=True); hw = t.mix(F, lin(kw), lin(kb)); col = t.mix(bawah, col, hw)
        N = s.gkabut.nodes; N['padat'].outputs[0].default_value = kp; N['hambur'].outputs[0].default_value = sl(a) * 1.3 if a['cakram'][0] else 0.; N['warnasurya'].outputs[0].default_value = lin(a['sinar'][0])
        for i in range(3): s.kurva(s.gkabut, f'nodes["surya"].inputs[{i}].default_value', 0, d.bingkai, arah[:, i], True)
        for i in range(3):
            v = lin(kw)[i] + (lin(kb)[i] - lin(kw)[i]) * f
            if np.ptp(v) < 1e-6: N['warna'].outputs[0].default_value[i] = v[0]
            else: s.kurva(s.gkabut, 'nodes["warna"].outputs[0].default_value', i, d.bingkai, v, True)
        kuat = nil('kuat', a['kuat'], b['kuat']); bg = t.n('ShaderNodeBackground', {0: col, 1: kuat}); hemat = t.n('ShaderNodeBackground', {0: t.mix(bawah, col0, hw), 1: kuat}); mx = t.n('ShaderNodeMixShader', {0: t.m('MAXIMUM', lp.outputs['Is Camera Ray'], lp.outputs['Is Glossy Ray'])}); nt.links.new(hemat.outputs[0], mx.inputs[1]); nt.links.new(bg.outputs[0], mx.inputs[2]); keluar = mx.outputs[0]     # pantulan cahaya cukup memakai langit tanpa awan dan bintang
        if d._tutup:
            tw, tk = d._tutup; v = np.array([float(nilai(tk, x)) for x in T]); N['warnatutup'].outputs[0].default_value = lin(tw); s.kurva(s.gkabut, 'nodes["tutup"].outputs[0].default_value', 0, d.bingkai, v, True); u = t.n('ShaderNodeValue'); s.kurva(nt, f'nodes["{u.name}"].outputs[0].default_value', 0, d.bingkai, v, True)
            m = t.n('ShaderNodeMixShader', {0: t.m('MULTIPLY', u.outputs[0], lp.outputs[0])}); nt.links.new(keluar, m.inputs[1]); nt.links.new(t.n('ShaderNodeBackground', {0: lin(tw)}).outputs[0], m.inputs[2]); keluar = m.outputs[0]
        nt.links.new(keluar, t.n('ShaderNodeOutputWorld').inputs[0]); w.cycles.sampling_method = 'MANUAL'; w.cycles.sample_map_resolution = 256
        l = bpy.data.lights.new('matahari', 'SUN'); l.angle = .03; o = bpy.data.objects.new('matahari', l); s.sc.collection.objects.link(o); l.color = lin(a['sinar'][0])[:3]; en = a['sinar'][1] + (b['sinar'][1] - a['sinar'][1]) * f; s.kurva(l, 'energy', 0, d.bingkai, en, True)
        if a is not b:
            for i in range(3): s.kurva(l, 'color', i, d.bingkai, lin(a['sinar'][0])[i] + (lin(b['sinar'][0])[i] - lin(a['sinar'][0])[i]) * f)
        for i, v in enumerate(np.array([Vector(-x).to_track_quat('-Z', 'Y').to_euler() for x in arah]).T): s.kurva(o, 'rotation_euler', i, d.bingkai, np.unwrap(v))
    # ----- sambungan
    def _ubin(s, d, p, blok, awal):
        pos, hadap, dongak, besar = p['pos'], p.get('hadap', 0), p.get('dongak', 0), p['besar']; R = Matrix.Rotation(math.radians(hadap), 3, 'Z') @ Matrix.Rotation(math.radians(dongak), 3, 'X'); c = np.array(pos, float); n = np.array(R @ Vector((0, -1, 0)))
        asp = s.rasio[0] / s.rasio[1]; w, h = (besar, besar) if blok else (besar * asp, besar); me = bpy.data.meshes.new('pintu'); q = [Vector(c + n * .02) + R @ Vector(v) for v in ((-w/2, 0, -h/2), (w/2, 0, -h/2), (w/2, 0, h/2), (-w/2, 0, h/2))]; me.from_pydata(q, [], [(0, 1, 2, 3)])
        uv = me.uv_layers.new(name='uva').data; m = bpy.data.materials.new('pintu'); t = NT(m.node_tree); T = d.waktu
        if blok:
            i = s.atlas.ambil(blok)[1]; u0, v0 = s.atlas.uv0(i); im = s.imA
            for k, (a, b) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv[k].uv = (u0 + (a * .996 + .002) / KOL, v0 + (b * .996 + .002) / KOL)
        else:
            for k, a in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv[k].uv = a
            im = s.gambar_sambung(d, awal)
        tx = t.n('ShaderNodeTexImage', {0: t.n('ShaderNodeUVMap', uv_map='uva').outputs[0]}, image=im, interpolation='Closest' if blok else 'Linear', extension='EXTEND').outputs[0]; e = t.n('ShaderNodeEmission', {0: tx, 1: .8 if blok else 1.}); L = p.get('lama', .8)
        if blok:
            v = np.array([float(nilai([(0, 1.), (.1, 1.), (.1 + L * .6, 0.)] if awal else [(d.detik - .1 - L * .6, 0.), (d.detik - .1, 1.)], x)) for x in T]); u = t.n('ShaderNodeValue'); s.kurva(m.node_tree, f'nodes["{u.name}"].outputs[0].default_value', 0, d.bingkai, v, True); nk = float(s.atlas.nyala[int(v0 * s.atlas.p) + 8, int(u0 * s.atlas.p) + 8]); b = t.n('ShaderNodeBsdfPrincipled', {'Base Color': tx, 'Roughness': .72, 'Emission Color': tx, 'Emission Strength': nk}); x = t.n('ShaderNodeMixShader', {0: u.outputs[0]}); m.node_tree.links.new(b.outputs[0], x.inputs[1]); m.node_tree.links.new(e.outputs[0], x.inputs[2]); o = t.n('ShaderNodeOutputMaterial'); m.node_tree.links.new(x.outputs[0], o.inputs[0])
        else: o = t.n('ShaderNodeOutputMaterial'); m.node_tree.links.new(e.outputs[0], o.inputs[0])
        me.materials.append(m); o = bpy.data.objects.new('pintu', me); s.sc.collection.objects.link(o)
        if blok: s.kurva(o, 'hide_render', 0, d.bingkai, np.array([float(x > L + .3 if awal else x < d.detik - L - .3) for x in T]), True)  # pintu hanya ada di sekitar sambungan
    def pose_pintu(s, p, blok):
        """posisi kamera yang membuat pintu tepat memenuhi layar (fov 50)"""
        R = Matrix.Rotation(math.radians(p.get('hadap', 0)), 3, 'Z') @ Matrix.Rotation(math.radians(p.get('dongak', 0)), 3, 'X'); n = np.array(R @ Vector((0, -1, 0))); f = math.tan(math.radians(25)); j = p['besar'] / 2 / f * (.90 / max(1, s.rasio[0] / s.rasio[1]) if blok else .985); c = np.array(p['pos'], float); return c + n * (j + .02), c
    def gambar_sambung(s, d, awal):
        i = [x[0] for x in s.daftar].index(d.nama); j = (i - 1) % len(s.daftar) if awal else (i + 1) % len(s.daftar); f = os.path.join(s.kerja, f'sambung_{s.daftar[j][0]}_{"akhir" if awal else "awal"}_{s.kunci(s.daftar[j][0])}.exr')
        if not os.path.exists(f) and not s.dalam and s.perintah: subprocess.run(s.perintah + ['sambung', s.daftar[j][0], 'akhir' if awal else 'awal'], check=True)
        if os.path.exists(f): return bpy.data.images.load(f)
        im = bpy.data.images.new('kosong', 4, 4); return im
    # ----- bangun satu adegan
    dalam = False; perintah = None; kerja = '.'
    def kunci(s, nama):
        from .mesin import kunci
        return kunci(s, nama)
    def bangun(s, nama):
        bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable('cycles'); s.sc = sc = bpy.context.scene; s.atlas = Atlas(); s._grupkabut(); s._bahan(); i, (_, detik, f) = next((i, x) for i, x in enumerate(s.daftar) if x[0] == nama); d = Adegan(s, nama, detik); d.irama(i); f(d); s.d = d
        if d.masuk: p, l = s.pose_pintu(*d.masuk); d.kam = [(0., p, l, dict(fov=50, lanjut=1))] + [k for k in d.kam if k[0] > .05]; s._ubin(d, *d.masuk, True)
        if d.keluar: p, l = s.pose_pintu(*d.keluar); d.kam = [k for k in d.kam if k[0] < detik - .05] + [(detik - 1 / s.fps, p, l, dict(fov=50, lanjut=1))]; s._ubin(d, *d.keluar, False)
        if not d.kam: raise ValueError(f'Adegan {nama} belum punya kamera')
        d.paskan()
        for b in list(d.isi): b.jadi()
        for b in d.isi: b.pancang()
        for o, i in d.lampu2: o.parent = i.o
        for e in d.efek: e()
        s._dunia(d); s._atlas(); s._kamera(d); sc.frame_start, sc.frame_end = 0, d.n - 1; sc.render.fps = s.fps; return d
    def _kamera(s, d):
        c = bpy.data.cameras.new('kamera'); o = bpy.data.objects.new('kamera', c); s.sc.collection.objects.link(o); s.sc.camera = o; c.sensor_fit = 'VERTICAL'; c.clip_end = 2000; c.clip_start = .02; o.rotation_mode = 'QUATERNION'; P, Q, A = [], [], []
        for t in d.waktu:
            p, l, fv, mr = d.pose(t); tepi = min(1, max(0, t) / .6, max(0, d.detik - t) / .6); g = d.goyang * tepi * np.linalg.norm(l - p) ** .5; fv *= 1 - .05 * s.hentak * d.pukul(t) * tepi; p = p + g * np.array([math.sin(t * 1.7), math.sin(t * 1.3 + 1), math.sin(t * 2.1 + 2)])
            f = Vector(l - p).normalized(); u = Vector((0, 0, 1)) if abs(f.z) < .9995 else Vector((0, 1, 0)); r = f.cross(u).normalized(); u = r.cross(f); M = Matrix((r, u, -f)).transposed() @ Matrix.Rotation(math.radians(mr), 3, 'Z')
            if d._sabet:
                ma, kl, ku = d._sabet
                for ar, x in ((ma, -max(0, 1 - max(0, t) / .24) ** 2), (kl, max(0, 1 - max(0, d.detik - t) / .2) ** 2)):
                    if ar and x: sb = dict(kiri=('Y', 1), kanan=('Y', -1), atas=('X', 1), bawah=('X', -1), putar=('Z', 1))[ar]; M = M @ Matrix.Rotation(math.radians(ku * x * sb[1]), 3, sb[0])
            q = M.to_quaternion()
            if Q and q.dot(Q[-1]) < 0: q.negate()
            P.append(p); Q.append(q); A.append(math.radians(fv))
        P, Q = np.array(P), np.array(Q)
        for i in range(3): s.kurva(o, 'location', i, d.bingkai, P[:, i])
        for i in range(4): s.kurva(o, 'rotation_quaternion', i, d.bingkai, Q[:, i])
        c.angle = A[0]; c.sensor_height = 24
        if d._fokus:
            tk, bk = d._fokus; tk = np.array([nilai(tk, x) if isinstance(tk, list) else tk for x in d.waktu], float); c.dof.use_dof = True; c.dof.aperture_blades = 0; s.kurva(c, 'dof.focus_distance', 0, d.bingkai, np.linalg.norm(tk - P, axis=1), True); bk = np.array([float(nilai(bk, x)) for x in d.waktu]) if isinstance(bk, list) else bk; s.kurva(c, 'dof.aperture_fstop', 0, d.bingkai, np.maximum(.004, 12 / np.tan(np.array(A) / 2) / 1000 / np.maximum(bk, 1e-3)) * np.ones(len(A)), True)
        s.kurva(c, 'lens', 0, d.bingkai, 12 / np.tan(np.array(A) / 2), True); d.o_kamera = o; d.lintasan = P
    def atur(s, mutu, exr=False):
        w, sp, _ = MUTU[mutu]; a, b = s.rasio; k = w * math.sqrt(16 / 9) / math.sqrt(b / a); sc = s.sc; r = sc.render; r.engine = 'CYCLES'; r.resolution_x = int(round(k / 2)) * 2; r.resolution_y = int(round(k * b / a / 2)) * 2; r.resolution_percentage = 100; c = sc.cycles; c.device = 'CPU'
        c.samples = sp; c.use_adaptive_sampling = False; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_prefilter = 'FAST'; c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 2; c.transparent_max_bounces = 6; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4.; c.blur_glossy = 1.; c.use_fast_gi = False; c.use_light_tree = False; s.bahan.cycles.emission_sampling = 'NONE'; r.use_persistent_data = True; r.use_motion_blur = mutu not in ('intip',); r.motion_blur_shutter = .4
        sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = s.kontras; i = r.image_settings
        if exr: i.file_format = 'OPEN_EXR'; i.color_mode = 'RGB'; i.color_depth = '16'
        else: i.file_format = 'PNG'; i.color_mode = 'RGB'; i.color_depth = '8'; i.compression = 20
    def gambar(s, f, ke): s.sc.frame_set(f); s.sc.render.filepath = ke; bpy.ops.render.render(write_still=True)
