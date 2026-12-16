# Efeitos sintetizados (apito, chute, rede, defesa, trave). Mono float32, 48 kHz, pico ~1.
import numpy as np
SR = 48000
rng = np.random.default_rng(7)
def _t(d): return np.arange(int(d * SR)) / SR
def _bp(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    m = np.clip((f - lo * .7) / (lo * .3), 0, 1) * np.clip((hi * 1.4 - f) / (hi * .4), 0, 1)
    return np.fft.irfft(X * m, len(x))
def _norm(x): return (x / (np.abs(x).max() + 1e-9)).astype(np.float32)

def whistle(d=.42, pulses=1):
    t = _t(d); f0 = 3150 + 40 * np.sin(2 * np.pi * 5 * t)
    ph = 2 * np.pi * np.cumsum(f0) / SR
    trill = .65 + .35 * np.sin(2 * np.pi * 38 * t)           # a bolinha do apito
    tone = np.sin(ph) + .25 * np.sin(2 * ph) + .08 * np.sin(3 * ph)
    air = _bp(rng.standard_normal(len(t)), 2500, 6000) * .35
    env = np.minimum(1, t / .015) * np.minimum(1, (d - t) / .06)
    x = (tone * trill + air) * env
    if pulses == 2: x = np.concatenate([x[:int(.18 * SR)] * np.minimum(1, (0.18 - _t(.18)) / .03), np.zeros(int(.07 * SR)), x])
    return _norm(x)
def kick():
    t = _t(.22); f = 140 * np.exp(-t * 18) + 55
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 26)
    click = _bp(rng.standard_normal(len(t)), 900, 4000) * np.exp(-t * 140) * .8
    leather = _bp(rng.standard_normal(len(t)), 300, 1200) * np.exp(-t * 55) * .5
    return _norm((body + click + leather) * np.minimum(1, t / .0015))
def net():
    t = _t(.75); n = rng.standard_normal(len(t))
    swish = _bp(n, 1200, 7000) * (np.minimum(1, t / .02) * np.exp(-t * 6.5))
    rustle = _bp(rng.standard_normal(len(t)), 400, 2500) * np.exp(-t * 4) * (.5 + .5 * np.abs(np.sin(2 * np.pi * 11 * t))) * .5
    thump = np.sin(2 * np.pi * 70 * t) * np.exp(-t * 30) * .5
    return _norm(swish + rustle + thump)
def save():
    t = _t(.25); n = rng.standard_normal(len(t))
    x = _bp(n, 150, 1100) * np.exp(-t * 35) + np.sin(2 * np.pi * 95 * t) * np.exp(-t * 28) * .7
    return _norm(x * np.minimum(1, t / .002))
def post():
    t = _t(1.1); x = np.zeros_like(t)
    for f, a, dk in ((612, 1, 4.5), (1347, .7, 6), (2214, .45, 8), (3380, .3, 11), (4710, .18, 14)):
        x += a * np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * np.exp(-t * dk)
    hit = _bp(rng.standard_normal(len(t)), 800, 5000) * np.exp(-t * 90) * .6
    return _norm((x + hit) * np.minimum(1, t / .001))
# nível de cada som (relativo); o total fica bem abaixo da voz
LEVEL = dict(whistle=.20, whistle_short=.15, kick=.30, net=.20, save=.24, post=.16)
LIB = dict(whistle=whistle(.55, 1), whistle_short=whistle(.32, 1), kick=kick(), net=net(), save=save(), post=post())
