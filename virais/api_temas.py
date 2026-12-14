"""Busca por tema pela YouTube Data API (100 unidades por busca). Alternativa a collect_temas.py quando o site do
YouTube recusa as buscas automáticas (resposta 403 "Sorry..."). Só vídeos de 4–20 min (videoDuration=medium) ou
+20 min (long), da última semana, ordenados por views.

Uso: python3 api_temas.py saida.json
A saída tem o formato {"videos": [{"id", "hits"}]}, que api_collect.py aceita como lista de IDs.
"""
import os, sys, json, time, datetime as dt, requests

API = 'https://www.googleapis.com/youtube/v3/search'
KEY = os.environ.get('YOUTUBE_API_KEY')
LOCAL = {'pt': 'BR', 'en': 'GB', 'es': 'ES', 'it': 'IT', 'fr': 'FR'}
M, L = 'medium', 'long'
BUSCAS = {
 'pt': [(q, M) for q in ['história do futebol', 'o que aconteceu com jogador', 'a verdade sobre futebol', 'curiosidades do futebol',
        'por que futebol', 'documentário futebol', 'polêmica futebol', 'neymar', 'palmeiras', 'flamengo', 'corinthians', 'santos',
        'vasco', 'cruzeiro', 'grêmio', 'internacional', 'botafogo', 'são paulo fc', 'fluminense', 'atlético mineiro', 'benfica',
        'cristiano ronaldo', 'vinicius jr', 'seleção brasileira']] + [('futebol ao vivo resenha', L), ('react futebol', L)],
 'es': [(q, M) for q in ['historia del fútbol', 'qué pasó con futbolista', 'el caso de futbolista', 'la verdad sobre fútbol',
        'destrozó su carrera', 'por qué fútbol', 'curiosidades fútbol', 'lamine yamal', 'messi', 'barcelona', 'real madrid',
        'mbappé', 'cristiano ronaldo', 'américa', 'chivas', 'cruz azul', 'boca juniors', 'river plate', 'atlético de madrid',
        'liga mx', 'selección argentina', 'selección mexicana', 'vinicius']] + [('reaccionando fútbol', L), ('liga mx en vivo', L)],
 'en': [(q, M) for q in ['the story of footballer', 'what happened to footballer', 'football history', 'football explained',
        'rise and fall football', 'manchester united', 'arsenal', 'liverpool', 'chelsea', 'premier league', 'ronaldo', 'messi',
        'haaland']] + [('watchalong', L)],
 'it': [(q, M) for q in ['storia del calcio', 'che fine ha fatto calciatore', 'calcio spiegato', 'juventus', 'inter', 'milan',
        'napoli', 'roma calcio']],
 'fr': [(q, M) for q in ['histoire du foot', 'que devient footballeur', 'foot expliqué', 'psg', 'om marseille', 'mbappé',
        'ligue 1', 'équipe de france']],
}

def main(out_path):
    after = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=7)).strftime('%Y-%m-%dT%H:%M:%SZ')
    hits, n = {}, 0
    for lang, qs in BUSCAS.items():
        for q, dur in qs:
            for att in range(3):
                r = requests.get(API, params={'part': 'id', 'q': q, 'type': 'video', 'order': 'viewCount', 'maxResults': 50,
                                              'publishedAfter': after, 'relevanceLanguage': lang, 'regionCode': LOCAL[lang],
                                              'videoDuration': dur, 'key': KEY}, timeout=30)
                if r.status_code == 200: break
                if r.status_code == 403: raise SystemExit(f'cota esgotada ou chave recusada: {r.text[:300]}')
                time.sleep(2 + 3 * att)
            n += 1
            for it in r.json().get('items', []):
                hits.setdefault(it['id']['videoId'], []).append([lang, q, 'api_' + dur])
        print(lang, 'buscas', n, 'vídeos', len(hits), flush=True)
    json.dump({'videos': [{'id': k, 'hits': v} for k, v in hits.items()]}, open(out_path, 'w'), ensure_ascii=False)
    print('fim', n, 'buscas (', n * 100, 'unidades ),', len(hits), 'vídeos')

if __name__ == '__main__':
    main(sys.argv[1])
