#!/usr/bin/env python3
"""Gera data/comparativo/{ipf,gpc,wrpf}.json a partir do repositorio do Open Powerlifting.
Uso: gerar_comparativo.py <repo_opl> <saida>
Criterio (igual a aba DADOS COMPARATIVOS): so provas de 3 movimentos; IPF = Raw sem wraps
(federacao IPF e filiadas); GPC e WRPF (e afiliadas) = Raw com e sem wraps; cada atleta conta
uma vez, com o melhor total na categoria."""
import csv, datetime, json, os, re, statistics, sys
from collections import defaultdict

repo, out = sys.argv[1], sys.argv[2]
md = os.path.join(repo, 'meet-data')

src = open(os.path.join(repo, 'crates/opltypes/src/federation.rs'), encoding='utf-8').read()
i = src.index('pub fn sanctioning_body'); j = src.index('\n    }\n', i)
ipf_fed = {'IPF'}
for m in re.finditer(r'Federation::(\w+)\s*=>\s*Some\(Federation::IPF\)', src[i:j]):
    ipf_fed.add(m.group(1).upper().lstrip('_'))

CLASSES = {
 'IPF': {'M': ['59','66','74','83','93','105','120','120+'], 'F': ['47','52','57','63','69','76','84','84+']},
 'GPC': {'M': ['52','56','60','67.5','75','82.5','90','100','110','125','140','140+'],
         'F': ['44','48','52','56','60','67.5','75','82.5','90','90+','100','110','110+']},
}
CLASSES['WRPF'] = CLASSES['GPC']
EQ_OK = {'IPF': {'Raw'}, 'GPC': {'Raw', 'Wraps'}, 'WRPF': {'Raw', 'Wraps'}}

def grupo(fed):
    f = fed.upper().lstrip('_')
    if f in ipf_fed: return 'IPF'
    if f.startswith('GPC'): return 'GPC'
    if f.startswith('WRPF'): return 'WRPF'

def num(x):
    try:
        v = float(x); return v if v > 0 else None
    except (TypeError, ValueError):
        return None

melhor = {g: {} for g in CLASSES}
for d in os.listdir(md):
    p = os.path.join(md, d)
    if not os.path.isdir(p): continue
    for m in os.listdir(p):
        mp = os.path.join(p, m)
        try:
            meta = list(csv.DictReader(open(os.path.join(mp, 'meet.csv'), encoding='utf-8')))[0]
            g = grupo(meta.get('Federation') or '')
            if not g: continue
            ano = int((meta.get('Date') or '0')[:4] or 0); pais = meta.get('MeetCountry', '')
            uf_meet = meta.get('MeetState', '')
            rows = list(csv.DictReader(open(os.path.join(mp, 'entries.csv'), encoding='utf-8')))
        except Exception:
            continue
        for r in rows:
            if r.get('Event') != 'SBD' or r.get('Equipment') not in EQ_OK[g]: continue
            if r.get('Place') in ('DQ', 'NS', 'DD', 'G'): continue
            t = num(r.get('TotalKg')); s = r.get('Sex'); cl = r.get('WeightClassKg')
            a, b, c = num(r.get('Best3SquatKg')), num(r.get('Best3BenchKg')), num(r.get('Best3DeadliftKg'))
            if not t or s not in ('M', 'F') or cl not in CLASSES[g][s] or not (a and b and c): continue
            nome = re.sub(r'\s*#\d+$', '', r.get('Name') or '')
            k = (s, cl, r.get('Name'))
            if k not in melhor[g] or t > melhor[g][k][0]:
                melhor[g][k] = (t, a, b, c, ano, r.get('State', '') or uf_meet, pais, nome, (meta.get('Federation') or '').upper())

def percs(v, passo=1):  # v em ordem decrescente
    return [round(v[min(len(v) - 1, int(len(v) * q / 100))], 1) for q in range(0, 100, passo)]

DESDE = [0, 2020, 2022, 2024]

def top10(lst, desde=0, estado=False):
    sub = [x for x in sorted(lst, key=lambda x: -x[0]) if x[4] >= desde][:10]
    if estado: return [[x[7], x[0], x[4]] for x in sub]
    return [[x[7], x[0], x[5], x[4], x[8]] for x in sub]

def bloco(lst, local=False, estado=False):
    lst = sorted(lst, key=lambda x: -x[0])
    v = [x[0] for x in lst]
    it = {'n': len(v), 'media': round(statistics.mean(v), 1)}
    if local:   # Brasil / estado: totais e anos completos (sem nomes) para posicao exata e filtro de ano
        it['v'] = v; it['y'] = [x[4] for x in lst]
        it['top'] = {str(d): top10(lst, d, estado) for d in DESDE}
    else:       # mundo: percentis de 1 em 1% e totais em posicoes de referencia
        it['perc'] = percs(v)
        it['pos'] = {str(n): v[n - 1] for n in (1, 3, 10, 25, 50, 100, 250, 500, 1000) if n <= len(v)}
        it['top'] = top10(lst)
    if not estado:
        shares = [(x[1] / x[0] * 100, x[2] / x[0] * 100, x[3] / x[0] * 100) for x in lst]
        it['share'] = [round(statistics.mean(s[k] for s in shares), 2) for k in range(3)]
        it['lift'] = [percs(sorted((x[1 + k] for x in lst), reverse=True), 5) for k in range(3)]
    return it

os.makedirs(out, exist_ok=True)
meta_out = {'fonte': 'Open Powerlifting (domínio público)', 'gerado': datetime.date.today().isoformat(),
            'criterio': 'Só provas de 3 movimentos. IPF: Raw sem wraps. GPC e WRPF: Raw com e sem wraps. Cada atleta conta uma vez, com o melhor total na categoria.'}
for g in CLASSES:
    cats = defaultdict(list)
    for (s, cl, _), x in melhor[g].items(): cats[(s, cl)].append(x)
    res = {}
    for (s, cl), lst in cats.items():
        if len(lst) < 5: continue
        item = bloco(lst)
        br = [x for x in lst if x[6] == 'Brazil']
        if len(br) >= 5: item['br'] = bloco(br, local=True)
        if g == 'IPF':
            ufs = {}
            for u in sorted({x[5] for x in br if x[5]}):
                sub = [x for x in br if x[5] == u]
                ufs[u] = bloco(sub, local=True, estado=True)
            if ufs: item['uf'] = ufs
        res[f'{s}|{cl}'] = item
    json.dump({'meta': meta_out, 'cats': res}, open(os.path.join(out, g.lower() + '.json'), 'w'),
              separators=(',', ':'), ensure_ascii=False)
for g in CLASSES:
    d = json.load(open(os.path.join(out, g.lower() + '.json')))['cats']
    k = 'M|83' if 'M|83' in d else 'M|82.5'
    print(g, k, d[k]['n'], d[k]['media'], d[k]['top'][:2], d[k].get('br', {}).get('n'), os.path.getsize(os.path.join(out, g.lower() + '.json')))
