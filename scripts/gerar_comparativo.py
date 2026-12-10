#!/usr/bin/env python3
"""Gera data/comparativo/{ipf,gpc,wrpf}.json a partir do repositorio do Open Powerlifting.
Uso: gerar_comparativo.py <repo_opl> <saida> [--so-faixas]
Faixas etarias (IPF, GPC e WRPF, idade = ano da prova - ano de nascimento, como a IPF): Sub-Junior 14 a 18,
Junior 19 a 23, Master 40+ e M1 40-49, M2 50-59, M3 60-69, M4 70+. Geram {fed}-{faixa}.json (Mundo e Brasil,
sem estado, minimo de 5 atletas por categoria). Sem ano de nascimento, usa a Division da prova.
--so-faixas gera apenas esses tres arquivos e nao mexe em ipf/gpc/wrpf.json.
Criterio (igual a aba DADOS COMPARATIVOS): so provas de 3 movimentos; IPF = Raw sem wraps
(federacao IPF e filiadas); GPC e WRPF (e afiliadas) = Raw com e sem wraps; cada atleta conta
uma vez, com o melhor total na categoria."""
import csv, datetime, json, os, re, statistics, sys
from collections import defaultdict

repo, out = sys.argv[1], sys.argv[2]
SO_FAIXAS = '--so-faixas' in sys.argv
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
FAIXAS = {'subjr': 'Sub-Júnior (14 a 18 anos)', 'jr': 'Júnior (19 a 23 anos)', 'master': 'Master (40 anos ou mais)',
          'm1': 'Master 1 (40 a 49 anos)', 'm2': 'Master 2 (50 a 59 anos)', 'm3': 'Master 3 (60 a 69 anos)', 'm4': 'Master 4 (70 anos ou mais)'}
melhor_f = {(g, f): {} for g in CLASSES for f in FAIXAS}

def faixas(ano, by, age, div, g):
    # idade = ano da prova - ano de nascimento (como a IPF); sem ele, usa a idade informada na prova
    idade = None
    try:
        idade = ano - int(by)
    except (TypeError, ValueError):
        try: idade = int(float(age))
        except (TypeError, ValueError): pass
    if idade is not None and 10 < idade < 100:
        r = []
        if 14 <= idade <= 18: r.append('subjr')
        elif 19 <= idade <= 23: r.append('jr')
        elif idade >= 40:
            r += ['master', 'm1' if idade < 50 else 'm2' if idade < 60 else 'm3' if idade < 70 else 'm4']
        return r
    if g != 'IPF': return []
    d = (div or '').lower()
    return ['subjr'] if d.startswith('sub') else ['jr'] if d.startswith('junior') else ['master'] if d.startswith('master') else []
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
            for fx in faixas(ano, r.get('BirthYear'), r.get('Age'), r.get('Division'), g):
                kf = (s, cl, r.get('Name'))
                if kf not in melhor_f[(g, fx)] or t > melhor_f[(g, fx)][kf][0]:
                    melhor_f[(g, fx)][kf] = (t, a, b, c, ano, r.get('State', '') or uf_meet, pais, nome, (meta.get('Federation') or '').upper())


import unicodedata
PART = {'de', 'da', 'do', 'das', 'dos', 'e', 'di', 'del'}
def toks(n):
    n = unicodedata.normalize('NFKD', n or '').encode('ascii', 'ignore').decode().lower()
    return [t for t in re.split(r'[^a-z]+', n) if t and t not in PART]

def dedup_br(d):
    """Une grafias do mesmo brasileiro (ex.: 'Remi de Carvalho' e 'Remi Carvalho'): mesma categoria, mesmo primeiro e
    ultimo nome e nome mais curto contido no mais longo. Fica o melhor total, com o nome mais completo. So brasileiros."""
    grupos = defaultdict(list)
    for k, x in d.items():
        if x[6] == 'Brazil': grupos[(k[0], k[1])].append(k)
    n = 0
    for keys in grupos.values():
        keys.sort(key=lambda k: (-len(toks(d[k][7])), -len(d[k][7])))
        mantidos = []
        for k in keys:
            tk = toks(d[k][7]); hit = None
            if len(tk) >= 2:
                for kk in mantidos:
                    tt = toks(d[kk][7])
                    if ((tt[0] == tk[0] and tt[-1] == tk[-1] and set(tk) <= set(tt)) or set(tt) == set(tk)) and (len(tt) > len(tk) or ('#' not in k[2] and '#' not in kk[2] and k[2] != kk[2])):
                        hit = kk; break
            if hit:
                if d[k][0] > d[hit][0]:
                    x = d[k]; d[hit] = x[:7] + (d[hit][7],) + x[8:]
                del d[k]; n += 1
            else:
                mantidos.append(k)
    return n

for g_ in melhor: print('nomes unidos', g_, dedup_br(melhor[g_]))
for k_ in melhor_f: dedup_br(melhor_f[k_])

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
for gf, (fx, rotulo) in [(g_, (f_, FAIXAS[f_])) for g_ in CLASSES for f_ in FAIXAS]:
    cats = defaultdict(list)
    for (s_, cl, _), x in melhor_f[(gf, fx)].items(): cats[(s_, cl)].append(x)
    res = {}
    for (s_, cl), lst in cats.items():
        if len(lst) < 5: continue
        item = bloco(lst)
        br = [x for x in lst if x[6] == 'Brazil']
        if len(br) >= 5: item['br'] = bloco(br, local=True)
        res[f'{s_}|{cl}'] = item
    m2 = dict(meta_out, faixa=rotulo, criterio=meta_out['criterio'] + ' Faixa etária: ' + rotulo + ', pela idade no ano da prova (como a IPF); sem ano de nascimento, usa a idade informada.')
    json.dump({'meta': m2, 'cats': res}, open(os.path.join(out, gf.lower() + '-' + fx + '.json'), 'w'), separators=(',', ':'), ensure_ascii=False)
    print('faixa', gf, fx, len(res), 'categorias,', sum(v['n'] for v in res.values()), 'atletas')
if SO_FAIXAS: sys.exit(0)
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
