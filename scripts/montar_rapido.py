"""Montagem rápida: roda o motor do canal (scripts/montar_video.py) sem alterar o arquivo dele e com estas diferenças
(feita no vídeo do campeão rebaixado, Claude_Duet 13; refaz só o que mudou):
  1. a detecção de cena de cada corte fica guardada em build/cenas/<corte>.json (só é medida uma vez);
  2. os cards entram em ~12 trechos do vídeo, 3 de cada vez e com cache, em vez de uma passagem inteira para cada 10 cards:
     corrigir um card ou uma cena refaz só aquele trecho;
  3. a trilha por capítulo (MUSICA, no EDL) é gerada aqui e mixada no volume do EDL (0,30 aprovado), com ducking sob a voz;
  4. a voz entra só com o básico: volume original, um ganho geral até -14 LUFS e limitador nos picos, sem EQ, compressão nem de-esser;
  5. mudou o recorte padrão de um corte (WATERMARK_CROP), as cenas dele são refeitas.

uso (da raiz, ou de trabalho/<video> no Claude_Duet):
  python3 scripts/montar_rapido.py <edl.py> build/<nome>.mp4 [--final] [--sheet-only]
"""
import os, subprocess, sys

args = sys.argv[1:]; motor = os.path.abspath("scripts/montar_video.py"); src = open(motor).read()
sys.path.insert(0, os.path.dirname(motor))


def troca(a, b):
    global src
    if src.count(a) != 1: raise SystemExit(f"montar_video.py mudou: trecho esperado não encontrado\n{a[:120]}")
    src = src.replace(a, b)


# 1. cenas guardadas
troca("def scenes(f):\n    if f not in _sc:\n", '''def scenes(f):
    cj = "build/cenas/" + os.path.basename(f)[:-4] + ".json"
    if f not in _sc and os.path.exists(cj): _sc[f] = json.load(open(cj))
    if f not in _sc:
''')
troca("    return _sc[f]\n", "        os.makedirs('build/cenas', exist_ok=True); json.dump(_sc[f], open(cj, 'w'))\n    return _sc[f]\n")
troca("def cropdet(f, ss, d):\n", "def cropdet(f, ss, d):\n    if os.path.basename(f).startswith('sim_'): return None      # simulação: fundo escuro não é borda preta\n")

# 2. cor e cards por trecho, em paralelo
a, b = src.index("# ---------- cor por trecho"), src.index("video = cur\n")
src = src[:a] + '''
GRADE = getattr(edl, "GRADE", [])
ovs = sorted(edl.OVER, key=lambda o: o["t0"]); FT = fr(TOTAL)
livres = [f for f in sorted({fr(s["t"]) for s in shots}) if not any(fr(o["t0"]) - 2 < f < fr(o["t1"]) + 2 for o in ovs)]
alvo = FT / 12; cortes_ = [0]                                       # ~12 trechos, sempre começando num corte sem card na tela
for f in livres:
    if f - cortes_[-1] >= alvo and FT - f > alvo / 3: cortes_.append(f)
cortes_.append(FT)


def trecho(j):
    f0, f1 = cortes_[j], cortes_[j + 1]; T0 = f0 / FPS; oo = [o for o in ovs if f0 <= fr(o["t0"]) < f1]
    ins, fl, fx = ["-ss", f"{max(0, (f0 - .5) / FPS):.5f}", "-i", base], [], ["setpts=N/(%d*TB)" % FPS]
    for t0, t1, kind in GRADE:
        g0, g1 = fr(t0) / FPS - T0, fr(t1) / FPS - .001 - T0
        if g1 <= 0 or g0 >= (f1 - f0) / FPS: continue
        en = f"enable='between(t\\\\,{g0:.4f}\\\\,{g1:.4f})'"
        if kind == "bw": fx.append(f"hue=s=0:{en}")
        else: fx += [f"eq=saturation=0.5:brightness=-0.03:{en}", f"colorbalance=rs=-0.07:gs=-0.01:bs=0.09:rm=-0.05:bm=0.06:{en}"]
    fl.append(f"[0:v]{','.join(fx)}[b]"); last = "b"
    for k, o in enumerate(oo):
        ins += ["-itsoffset", f"{fr(o['t0']) / FPS - T0:.4f}", "-i", card_file(o["params"], True)]
        fl.append(f"[{k + 1}:v]format=rgba[o{k}];[{last}][o{k}]overlay=eof_action=pass:format=auto[v{k}]"); last = f"v{k}"
    if f1 == FT: fl.append(f"[{last}]fade=t=out:st={TOTAL - 1 - T0:.3f}:d=1[vend]"); last = "vend"
    out = f"{B}/tr_{j:02d}.mp4"; marca = hashlib.md5((";".join(fl) + str(ins) + str(FINAL) + "".join(open(f"{B}/shots/{s['i']:03d}.mp4.key").read() for s in shots if f0 <= fr(s["t"]) < f1)).encode()).hexdigest()
    if os.path.exists(out) and os.path.exists(out + ".key") and open(out + ".key").read() == marca: return out
    sh("ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(fl), "-map", f"[{last}]", "-frames:v", str(f1 - f0), *ENC, out)
    got = int(sh("ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", out))
    if got != f1 - f0: raise SystemExit(f"trecho {j}: {got} quadros em vez de {f1 - f0}")
    open(out + ".key", "w").write(marca); print(f"trecho {j} {T0:.1f}-{f1 / FPS:.1f}s, {len(oo)} cards", flush=True); return out


with ThreadPoolExecutor(3) as ex: partes_ = list(ex.map(trecho, range(len(cortes_) - 1)))
with open(f"{B}/trechos.txt", "w") as fl_: fl_.write("".join(f"file '{os.path.basename(p)}'\\n" for p in partes_))
cur = f"{B}/com_cards.mp4"; sh("ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", f"{B}/trechos.txt", "-c", "copy", cur)
''' + src[b:]

# 3. trilha e mixagem
M = None
if "--sheet-only" not in args and "--music" not in args and "\nMUSICA" in open(args[0]).read():
    trilha = "build/trilha.wav"; print(subprocess.run([sys.executable, "scripts/trilha_musica.py", args[0], trilha], capture_output=True, text=True, check=True).stdout, flush=True); args += ["--music", trilha]
troca("volume=0.22[mus]", "volume={edl.MUSICA['volume']}[mus]"); troca('"-b:a", "192k"', '"-b:a", "320k"')
# 3b. voz só com o básico (pedido do Rafa em 29/12/2026): sem EQ, compressão nem de-esser; um ganho geral só, até -14 LUFS, e limitador nos picos
troca('"-af", VOICE, "-ar"', '"-af", "anull", "-ar"')
troca('[1:a][hit]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.0:LRA=9[a]', '[1:a][hit]amix=inputs=2:duration=first:normalize=0,@GANHO@[a]')
troca('[n2][duck][hit]amix=inputs=3:duration=first:normalize=0,loudnorm=I=-14:TP=-1.0:LRA=9[a]', '[n2][duck][hit]amix=inputs=3:duration=first:normalize=0,@GANHO@[a]')
troca('sh("ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", fl, "-map", "0:v"', '''
import re
def lufs(g):
    r = subprocess.run(["ffmpeg", "-nostats", "-v", "info", *ins, "-filter_complex", fl.replace("@GANHO@", f"volume={g:.2f}dB,alimiter=limit=0.87:attack=5:release=60:level=false:latency=true,ebur128=peak=true:framelog=quiet"), "-map", "[a]", "-t", f"{TOTAL:.3f}", "-f", "null", "-"], capture_output=True, text=True).stderr
    r = r[r.rindex("Summary:"):]; return float(re.search(r"I:\\s+(-?[\\d.]+)", r)[1]), float(re.search(r"Peak:\\s+(-?[\\d.]+)", r)[1])


if "@GANHO@" in fl:
    g = 0.0
    for _ in range(3):
        i_, pk = lufs(g); print(f"mixagem: ganho {g:+.2f} dB -> {i_} LUFS, pico {pk} dBFS", flush=True)
        if abs(-14 - i_) < .15: break
        g += -14 - i_
    fl = fl.replace("@GANHO@", f"volume={g:.2f}dB,alimiter=limit=0.87:attack=5:release=60:level=false:latency=true")
sh("ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", fl, "-map", "0:v"''')
# folha de contato: quadros tirados em paralelo
troca('''sh("ffmpeg", "-y", "-v", "error", "-ss", f"{tt:.3f}", "-i", OUT, "-frames:v", "1", "-vf", "scale=320:180", o); ims.append(o)''',
      '''FILA.append(EXF.submit(sh, "ffmpeg", "-y", "-v", "error", "-ss", f"{tt:.3f}", "-i", OUT, "-frames:v", "1", "-vf", "scale=320:180", o)); ims.append(o)''')
troca("rows = []\nfor s in shots:", "rows = []; EXF = ThreadPoolExecutor(4); FILA = []\nfor s in shots:")
troca("per = 24; base_out", "for q_ in FILA: q_.result()\nper = 24; base_out")
# o recorte padrão do corte (WATERMARK_CROP) entra na chave da cena: mudou o recorte, a cena é refeita
troca("+ RCODE).hexdigest()", "+ RCODE).hexdigest() + '|' + str([edl.WATERMARK_CROP.get(q.get('cut')) for q in s.get('panels', [s])])")
sys.argv = [motor] + args
exec(compile(src, motor, "exec"), {"__name__": "__main__", "__file__": motor})
