#!/usr/bin/env python3
"""Збирає сторінки camel.in.ua: / (українська), /ru/, /en/, /pt/.
Редагувати ТІЛЬКИ src/site.txt (там усі 4 мови: класи u, r, e, pt), потім: python3 build.py
index.html, ru/, en/, pt/ і sitemap.xml створюються автоматично."""
import re, json, os, datetime
os.chdir(os.path.dirname(os.path.abspath(__file__)))
BASE = 'https://camel.in.ua'
L = {
 'uk': dict(c='u', path='/', loc='uk_UA', title='Верблюдівництво України',
  desc='Верблюдівництво України — створюємо нову галузь з нуля: верблюдиця Каліма, поле на Поліссі, Караванні шляхи України та Верблюжа пошта.'),
 'ru': dict(c='r', path='/ru/', loc='ru_RU', title='Верблюдоводство Украины',
  desc='Верблюдоводство Украины — создаём новую отрасль с нуля: верблюдица Калима, поле на Полесье, Караванные пути Украины и Верблюжья почта.'),
 'en': dict(c='e', path='/en/', loc='en_US', title='Camel Farming Ukraine',
  desc='Camel Farming Ukraine: we are building a new industry from scratch with Kalima the camel, a field in Polissia, the Caravan Routes of Ukraine and the Camel Post.'),
 'pt': dict(c='pt', path='/pt/', loc='pt_PT', title='Criação de Camelos da Ucrânia',
  desc='Criação de Camelos da Ucrânia: estamos a criar um novo setor do zero, com a camela Kalima, um campo na Polésia, as Rotas de Caravanas da Ucrânia e o Correio de Camelo.'),
}
# Підписи до фото та службові написи: українською -> ru, en, pt
T = {
 'Ворон Лакі на рукавиці, верблюдиця Каліма і вівчарка Макс разом': ('Ворон Лаки на перчатке, верблюдица Калима и овчарка Макс вместе','Lucky the raven on a glove with Kalima the camel and Max the shepherd dog','O corvo Lucky na luva, com a camela Kalima e o pastor-alemão Max'),
 'Ворон Лакі розправив крила між горбами Каліми': ('Ворон Лаки расправил крылья между горбами Калимы','Lucky the raven spreading his wings between Kalima\'s humps','O corvo Lucky de asas abertas entre as bossas da Kalima'),
 'Ворон Лакі сідає між горбами Каліми, під нею сидить пес Макс': ('Ворон Лаки садится между горбами Калимы, под ней сидит пёс Макс','Lucky the raven landing between Kalima\'s humps, Max the dog sitting below','O corvo Lucky a pousar entre as bossas da Kalima, com o cão Max sentado em baixo'),
 'Ворон Лакі сідає між горбами верблюдиці Каліми, під нею сидить вівчарка Макс': ('Ворон Лаки садится между горбами верблюдицы Калимы, под ней сидит овчарка Макс','Lucky the raven landing between the humps of Kalima the camel, Max the shepherd dog sitting below','O corvo Lucky a pousar entre as bossas da camela Kalima, com o pastor-alemão Max sentado em baixo'),
 'Каліма біля огорожі': ('Калима у ограды','Kalima by the fence','Kalima junto à cerca'),
 'Каліма в перші дні біля нової огорожі': ('Калима в первые дни у новой ограды','Kalima in her first days by the new fence','Kalima nos primeiros dias, junto à nova cerca'),
 'Каліма дивиться в камеру': ('Калима смотрит в камеру','Kalima looking at the camera','Kalima a olhar para a câmara'),
 'Каліма, вівчарка Макс і ворон Лакі біля огорожі': ('Калима, овчарка Макс и ворон Лаки у ограды','Kalima, Max the shepherd dog and Lucky the raven by the fence','Kalima, o pastor-alemão Max e o corvo Lucky junto à cerca'),
 'Максим Краснокутський і Руслан Скороход з верблюдицею Калімою': ('Максим Краснокутский и Руслан Скороход с верблюдицей Калимой','Maksym Krasnokutskyi and Ruslan Skorokhod with Kalima the camel','Maksym Krasnokutskyi e Ruslan Skorokhod com a camela Kalima'),
 'Пачка кави Cafés Pozo з верблюдом': ('Пачка кофе Cafés Pozo с верблюдом','A Cafés Pozo coffee pack with a camel','Pacote de café Cafés Pozo com um camelo'),
 'Руслан Скороход і Каліма взимку біля годівниці з сіном': ('Руслан Скороход и Калима зимой у кормушки с сеном','Ruslan Skorokhod and Kalima in winter by the hay feeder','Ruslan Skorokhod e a Kalima no inverno junto à manjedoura com feno'),
 'Пачка кави з верблюдом': ('Пачка кофе с верблюдом','A coffee pack with a camel','Pacote de café com um camelo'),
 'Пес Макс і Каліма відпочивають поруч біля огорожі': ('Пёс Макс и Калима отдыхают рядом у ограды','Max the dog and Kalima resting side by side by the fence','O cão Max e a Kalima a descansar lado a lado junto à cerca'),
 'Розділи': ('Разделы','Sections','Secções'), 'Розділи сторінки': ('Разделы страницы','On this page','Secções da página'), 'Фото': ('Фото','Photo','Foto'),
}
src = open('src/site.txt', encoding='utf-8').read()
CL = [v['c'] for v in L.values()]
alt = '\n'.join(f'<link rel="alternate" hreflang="{k}" href="{BASE}{v["path"]}">' for k, v in L.items()) + f'\n<link rel="alternate" hreflang="x-default" href="{BASE}/">'
REDIR = '''<script>(function(){var P={ru:'/ru/',en:'/en/',pt:'/pt/'},s='';try{s=localStorage.getItem('lang-choice')||''}catch(e){}
if(s!=='uk'&&!P[s]){if(/bot|crawl|spider/i.test(navigator.userAgent))s='uk';else s=(navigator.languages||[navigator.language||'']).map(function(x){return x.slice(0,2).toLowerCase()}).filter(function(x){return x==='uk'||P[x]})[0]||'en'}
if(P[s])location.replace(P[s]+location.search+location.hash)})()</script>'''
def one(s, a, b):
    assert s.count(a) == 1, (s.count(a), a); return s.replace(a, b)
def meta(s, attr, val):
    s, n = re.subn(r'(<meta (?:name|property)="' + re.escape(attr) + r'" content=")[^"]*(">)', lambda m: m[1] + val + m[2], s); assert n == 1, attr; return s
for i, (k, v) in enumerate(L.items()):
    s = src
    for c in CL:
        if c != v['c']:
            s = re.sub(rf'<span class="{c}">.*?</span>', '', s, flags=re.S)
            s = re.sub(rf'<div class="{c}" lang="\w+">.*?</div>\n?', '', s, flags=re.S)
    if i:
        for uk, tr in T.items():
            s = s.replace(f'alt="{uk}"', f'alt="{tr[i-1]}"').replace(f'aria-label="{uk}"', f'aria-label="{tr[i-1]}"')
        s = one(s, '<body>', f'<body class="{k}">')
    s = one(s, '<html lang="uk">', f'<!-- Створено build.py. Редагуйте src/site.txt -->\n<html lang="{k}">')
    s = re.sub(r'<title>.*?</title>', f'<title>{v["title"]}</title>', s, count=1)
    for a in ('og:title', 'og:site_name'): s = meta(s, a, v['title'])
    for a in ('description', 'og:description'): s = meta(s, a, v['desc'])
    s = meta(s, 'og:url', BASE + v['path'])
    s = re.sub(r'<meta property="og:locale:alternate"[^>]*>\n', '', s); s = meta(s, 'og:locale', v['loc'])
    ld = {'@context': 'https://schema.org', '@type': 'WebSite', 'name': v['title'], 'alternateName': [x['title'] for x in L.values() if x is not v] + ['camel.in.ua'], 'url': BASE + '/', 'inLanguage': k}
    s = one(s, f'<link rel="canonical" href="{BASE}/">', f'<link rel="canonical" href="{BASE}{v["path"]}">\n{alt}\n<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>' + ('' if i else '\n' + REDIR))
    s = re.sub(r'\b(src|href)="([\w-]+\.(?:jpg|png))"', r'\1="/\2"', s)
    s = s.replace(f'data-l="{k}"', f'aria-current="true" data-l="{k}"')
    s = one(s, '<span id="c-lang">UA</span>', f'<span id="c-lang">{"UA" if k == "uk" else k.upper()}</span>')
    out = v['path'].strip('/')
    if out: os.makedirs(out, exist_ok=True)
    open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(s)
today = datetime.date.today().isoformat()
x = '\n'.join(f'    <xhtml:link rel="alternate" hreflang="{k}" href="{BASE}{v["path"]}"/>' for k, v in L.items()) + f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{BASE}/"/>'
open('sitemap.xml', 'w', encoding='utf-8').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + ''.join(f'  <url><loc>{BASE}{v["path"]}</loc><lastmod>{today}</lastmod>\n{x}\n  </url>\n' for v in L.values()) + f'  <url><loc>{BASE}/manifest/</loc><lastmod>2026-12-31</lastmod></url>\n' + f'  <url><loc>{BASE}/podlinnost/</loc><lastmod>2026-12-31</lastmod></url>\n' + '</urlset>\n')
print('ok')
