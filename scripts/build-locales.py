"""Build human-reviewed English pages and a consistent, static language switch.

No network, translation service, model call or browser storage is used.
Unknown source text stops generation so changed copy cannot silently go untranslated.
"""
from pathlib import Path
import html
import json
import re

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'dist'
PAIRS = [('index.html', 'pt.html'), ('operations.html', 'operations-pt.html'),
         ('intelligence-en.html', 'intelligence.html'), ('applied-en.html', 'applied.html')]


def clean_switch(source):
    return re.sub(r'<span class="language-switch".*?</span>', '', source)


def english_page(name):
    source = clean_switch((DIST / (name + '.html')).read_text(encoding='utf-8'))
    mapping = json.loads((ROOT / 'scripts' / (name + '-en.json')).read_text(encoding='utf-8'))
    def translate(match):
        raw = match.group(0)
        key = html.unescape(raw.strip())
        if not key:
            return raw
        if key not in mapping:
            raise ValueError('Missing reviewed English copy: ' + key)
        return raw[:len(raw)-len(raw.lstrip())] + html.escape(mapping[key], quote=False) + raw[len(raw.rstrip()):]
    source = re.sub(r'(?<=>)[^<>]+(?=<)', translate, source)
    source = source.replace('lang="pt-BR"', 'lang="en"')
    for pt, en in [('pt.html', 'index.html'), ('operations-pt.html', 'operations.html'),
                   ('intelligence.html', 'intelligence-en.html'), ('applied.html', 'applied-en.html')]:
        source = source.replace('href="' + pt, 'href="' + en)
    for pt, en in [('Histórico da simulação', 'Simulation history'),
                   ('dashboard-title', 'dashboard-title')]:
        source = source.replace('aria-label="' + pt + '"', 'aria-label="' + en + '"')
    description = ('HubSpot case study, applied learning and fictional demonstrations of consultative selling and reliable integrations.'
                   if name == 'applied' else 'A synthetic-data project using Python, n8n and Power BI, with reconciled metrics and explicit quality controls.')
    source = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="' + description + '">', source)
    (DIST / (name + '-en.html')).write_text(source, encoding='utf-8')


def switch(page, en, pt):
    source = clean_switch((DIST / page).read_text(encoding='utf-8'))
    source = re.sub(r'<a href="(?:pt|index|operations|operations-pt)\.html">(?:Português|English)</a>', '', source)
    source = re.sub(r'<link rel="alternate"[^>]*>', '', source)
    source = source.replace('<link rel="stylesheet" href="language.css">', '')
    source = source.replace('<script src="language.js"></script>', '')
    label = 'Language' if page == en else 'Idioma'
    links = []
    for target, lang, text in [(en, 'en', 'EN'), (pt, 'pt-BR', 'PT')]:
        current = ' aria-current="page"' if page == target else ''
        title = 'English' if lang == 'en' else 'Português'
        links.append('<a data-language-switch href="' + target + '" lang="' + lang + '" hreflang="' + lang + '" aria-label="' + title + '"' + current + '>' + text + '</a>')
    control = '<span class="language-switch" role="group" aria-label="' + label + '">' + ''.join(links) + '</span>'
    source = source.replace('</nav>', control + '</nav>', 1)
    metadata = ''.join('<link rel="alternate" hreflang="' + lang + '" href="' + target + '">' for lang, target in [('en', en), ('pt-BR', pt), ('x-default', en)])
    source = source.replace('</head>', metadata + '<link rel="stylesheet" href="language.css"></head>')
    source = source.replace('</body>', '<script src="language.js"></script></body>')
    (DIST / page).write_text(source, encoding='utf-8')


if __name__ == '__main__':
    for name in ['applied', 'intelligence']:
        english_page(name)
    p = DIST / 'index.html'
    s = p.read_text(encoding='utf-8').replace('href="intelligence.html"', 'href="intelligence-en.html"').replace('Explore the intelligence project (Portuguese)', 'Explore the intelligence project')
    s = s.replace('href="applied.html" lang="pt-BR"', 'href="applied-en.html" lang="en"').replace('Explore integration and reliability · Português', 'Explore integration and reliability')
    p.write_text(s, encoding='utf-8')
    p = DIST / 'pt.html'
    p.write_text(p.read_text(encoding='utf-8').replace('>Skip to content<', '>Pular para o conteúdo<'), encoding='utf-8')
    for en, pt in PAIRS:
        for page in [en, pt]:
            switch(page, en, pt)
    print('Built English pages and EN/PT navigation for eight pages')
