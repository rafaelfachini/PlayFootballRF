# Narração do Garnacho — áudios gerados pelo Rafa (v4, estabilidade 50, similaridade 100, intensidade da clonagem 100)

Arquivos em `audio/rafa_v2/`. Edições pedidas pelo Rafa (tempos do Whisper; os cortes caem no silêncio entre as palavras):

- **Parte 1** (`parte_01`): tirar "e pagou caro por isso" (~34,0–35,2 s). No lugar entra "E o Garnátcho pagou um preço caro.", do começo
  da parte 2 (`parte_02` 0,0–1,7 s). Depois segue a parte 1 a partir de "Só que essa queda…".
- **Parte 2** (`parte_02`): começa em "Vamo entendê como tudo isso começou" (~2,6 s); a primeira frase já foi usada na parte 1.
- **Partes 3, 4 e 5:** inteiras.
- **Parte 6** (`parte_06`), montada assim:
  1. `corr_06_inicio` 0,0–6,4 s: "Antes disso, uma cena estranha. Contra o Leicester, o Garnátcho fais um golaço… e não comemora."
  2. `parte_06` de "O Bruno explica" (~7,5 s) até "e o United vence sem ele." (~24,9 s)
  3. `corr_06_inicio` 7,5–11,7 s: "Dois meses depois, contra o Ípsuitch, o United fica com déis."
  4. `parte_06` de "O Amorim precisa de um defensor" (~30,0 s) até "vai direto pro túnel." (~37,8 s)
  5. `corr_06_dois_anos` 0,0–7,3 s: "Dois anos antes, o Cristiano tinha feito a mesma coisa contra o Tóterram: saiu antes do apito final, direto pro vestiário."
     (o resto desse arquivo, "Final da Liga Europa…", não entra)
  6. `parte_06` de "O Garnátcho copiou a bicicleta" (~46,2 s) até o fim
- **Parte 7:** `corr_07_inicio` ("Final da Liga Europa, contra o Tóterram.") + `parte_07` a partir de "Se o United ganha…" (~11,2 s).
  O começo da `parte_07` ("Dois anos antes…" e o primeiro "Final da Liga Europa") não entra.

- **Partes 8 e 9:** inteiras.
- **Parte 10** (`parte_10`): até "um clube perguntou por ele." (pausa de 1,8 s para anúncio), depois "O Rretáfe… ainda criança.";
  "Então, ele destruiu a própria carreira?" vem da correção `corr_10_entao` (19_06_19, "E então, ele destruiu a própria carreira?");
  segue a `parte_10` de "Tem os dois lados" até "que ajuda muito."; o "Então é isso. Fui!" vem da correção `corr_10_final` (19_05_28).

Montagem: `python3 scripts/montar_edicao.py deliverables/garnacho_narracao_rafa_config.json audio/garnacho_narracao_v2.mp3`
→ **9:21**, pausas de ~0,3 s entre frases, 0,6 s entre blocos, 1,8 s nas pausas para anúncio (depois de "ele não copiou", "não ouve",
"vence na prorrogação" e "perguntou por ele"), 1,3 s depois de "própria carreira?" e antes do "Fui!", 1 s de silêncio no fim.
Conferido pela transcrição: todas as frases na ordem certa, nenhuma repetida, nenhum trecho descartado sobrando.
