"""Mix básico da narração (pedido do Rafa no vídeo 09: "faça só o básico, a qualidade do ElevenLabs já é boa").

1) ganhos: volume de cada arquivo para o mesmo nível (só ganho, sem EQ). Os valores vão como "ganho_db" no config do
   scripts/montar_edicao.py (com "acelerar_com": "psola" e "volume_fixo_db": 0).
       python3 scripts/masterizar_narracao.py ganhos Speed_1.wav Speed_2.wav ...
2) final: depois da montagem e da aceleração ("acelerar_com": "rubberband3").
       python3 scripts/masterizar_narracao.py final <narracao_montada.wav> <saida.wav> [alvo_lufs=-20]
   Só volume até o alvo, com limitador nos picos (-1,2 dBTP). Nada de EQ, compressor, de-esser ou passa-alta: o R3 não muda
   o timbre (±0,6 dB). (O PSOLA pedia passa-alta em 70 Hz e +1,2 dB acima de 7 kHz para desfazer o que ele mudava.)

Por que -20 LUFS e não -14: a voz do ElevenLabs tem picos ~23 dB acima do volume médio. Para chegar a -14 o limitador corta
até 12 dB dos picos em 27% da fala, e a voz muda de timbre (+3 a +4 dB nos graves e agudos em relação às vogais). Medido
no vídeo 09, contra os arquivos originais: -14 LUFS muda até 4 dB, -16 até 2 dB, -18 até 1 dB, -20 até 0,4 dB.
A versão anterior deste script (EQ de casamento, compressão, presença, de-esser, -14 LUFS) mudou o timbre da voz e foi
reprovada pelo Rafa.
"""
import re, subprocess, sys


def measure(f):
    o = subprocess.run(["ffmpeg", "-hide_banner", "-i", f, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", o)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", o)[-1])


def ganhos(files, alvo=-23.0):
    for f in files: print(f"{f}: ganho_db {alvo - measure(f)[0]:+.2f}")




def final(inp, out, alvo=-20.0):
    tmp = inp
    g = alvo - measure(tmp)[0]
    for _ in range(4):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af",
                        f"volume={g:.2f}dB,aresample=176400,alimiter=limit=0.87:attack=5:release=80:level=disabled:asc=1,aresample=44100",
                        "-c:a", "pcm_s16le", out], check=True)
        I, P = measure(out); print(f"ganho {g:+.2f} dB -> {I} LUFS, pico {P} dBTP")
        if abs(I - alvo) <= 0.1: break
        g += alvo - I


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "ganhos": ganhos(sys.argv[2:])
    elif len(sys.argv) >= 4 and sys.argv[1] == "final": final(sys.argv[2], sys.argv[3], float(sys.argv[4]) if len(sys.argv) > 4 else -20.0)
    else: print(__doc__)
