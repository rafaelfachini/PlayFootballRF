"""Código-fonte que entra no nome (hash) de cada card renderizado.

Antes o hash levava o mg/cards.html inteiro + mg/common.js: mexer em uma linha de um card mudava o nome de todos os
cards e o vídeo inteiro era renderizado de novo. Agora cada card leva só:
  - o código compartilhado: mg/common.js + o mg/cards.html sem as funções dos tipos de card (estilos, ajudantes,
    bgA, frameB, ticker...). Mudou algo daqui? Todos os cards renderizam de novo, como antes;
  - a função do próprio tipo (por exemplo `lower(t, dur) { ... }` dentro de `const A = {`).
Mudou só o `lower`? Só os A.lower renderizam de novo. Os outros cards continuam com o mesmo nome e são reaproveitados.
"""
import re

_MODELS = ("A", "B")
_SHARED_ENTRIES = {"bg"}  # entradas dos objetos A/B que todos os cards do modelo usam: ficam no código compartilhado
_cache = {}


def _split(html):
    """Devolve (código compartilhado, {"A.lower": código da função, ...})."""
    entries, shared = {}, html
    for m in _MODELS:
        start = re.search(rf"^const {m} = \{{\n", html, re.M)
        end = re.compile(r"^\};", re.M).search(html, start.end())
        body = html[start.end():end.start()]
        heads = list(re.finditer(r"^  (\w+)\(t, dur\) \{", body, re.M))
        for i, h in enumerate(heads):
            if h.group(1) in _SHARED_ENTRIES: continue
            code = body[h.start():heads[i + 1].start() if i + 1 < len(heads) else len(body)]
            entries[f"{m}.{h.group(1)}"] = code
            shared = shared.replace(code, f"/*{m}.{h.group(1)}*/\n", 1)
    return shared, entries


def card_src(card_type, root="."):
    """Texto a juntar aos parâmetros do card antes do md5: código compartilhado + função do tipo."""
    key = root
    if key not in _cache:
        html = open(f"{root}/mg/cards.html", encoding="utf-8").read()
        common = open(f"{root}/mg/common.js", encoding="utf-8").read()
        shared, entries = _split(html)
        _cache[key] = (shared + common, entries)
    shared, entries = _cache[key]
    return shared + entries.get(card_type, "")


if __name__ == "__main__":  # python3 scripts/card_hash.py: lista os tipos achados e o tamanho do código de cada um
    import os, sys
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    shared, entries = _split(open("mg/cards.html", encoding="utf-8").read())
    print(f"compartilhado: {len(shared)} caracteres")
    for k, v in entries.items(): print(f"{k:14s} {len(v):6d}")
    sys.exit(0 if entries else 1)
