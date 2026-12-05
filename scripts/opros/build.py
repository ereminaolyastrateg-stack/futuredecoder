"""Собирает данные анонимного опросника «Как сейчас и каким хочу» из карточек сфер жизни.

Источник: scripts/spheres/source_ru.json + tr_en.json (те же 132 карточки, что в саду).
Результат: quartz/static/opros/data.json — общий для RU и EN страниц.
Запуск: python3 scripts/opros/build.py
"""
import json, os, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts' / 'spheres'))
from build import SPHERES  # noqa: E402

src = json.loads((ROOT / 'scripts/spheres/source_ru.json').read_text())
tr = json.loads((ROOT / 'scripts/spheres/tr_en.json').read_text())
stories = json.loads((ROOT / 'scripts/opros/stories.json').read_text())
# география убрана: в лабе сигнал звучит как «в мире уже так», страна и город не называются (scripts/opros/neutral.json)
neutral = json.loads((ROOT / 'scripts/opros/neutral.json').read_text())
for _k, _ov in neutral['stories'].items():
    if _k in stories:
        stories[_k].update(_ov)
steps = json.loads((ROOT / 'scripts/opros/steps.json').read_text())  # первый шаг: кто уже так начинает, и без какого ресурса

spheres = []
by_sphere = {}
for ru, (slug, _tag, _en_slug, en) in SPHERES.items():
    s = {'id': slug, 'ru': ru, 'en': en, 'subs': []}
    spheres.append(s)
    by_sphere[ru] = s

subs = {}
for c in src:
    s = by_sphere[c['sphere']]
    key = c['sid']
    if key not in subs:
        te = tr['subs'].get(c['sub'], {})
        subs[key] = {'id': key, 'ru': c['sub'], 'en': te.get('name', c['sub']),
                     'q_ru': re.sub(r'\s*Дополнение v\d+:\s*', ' ', c['question']).strip(), 'q_en': te.get('question', ''), 'v': []}
        s['subs'].append(subs[key])
    ce = tr['cards'].get(c['id'], {})
    en_pr = ce.get('practices', [])
    ex = []
    for i, p in enumerate(c['practices']):
        if p['status'].startswith('Кандидат'):
            continue
        ex.append({'ru': p['text'], 'en': en_pr[i] if i < len(en_pr) else '', 'src': p.get('src', '')})
    subs[key]['v'].append({
        'id': c['id'], 'w': c['sc'],
        'n_ru': c['name'], 'n_en': ce.get('name', ''),
        't_ru': c['situation'], 't_en': ce.get('situation', ''),
        'p_ru': c['plus'], 'p_en': ce.get('plus', ''),
        'm_ru': c['minus'], 'm_en': ce.get('minus', ''),
        'ex': ex[:2],
    })
    st = stories.get(c['id'])
    if st:  # мини-история из одной фразы на базе фронтирного сигнала
        subs[key]['v'][-1].update({'s_ru': st['ru'], 's_en': st['en'],
            'g_ru': st['sig_ru'], 'g_en': st['sig_en'], 'g_src': st['src'], 'g_src_en': st.get('src_en', st['src']), 'g_date': st['date']})
    sp = steps.get(c['id'])
    if sp:
        subs[key]['v'][-1].update({'st_ru': sp['step_ru'], 'st_en': sp['step_en'], 'hw_ru': sp['how_ru'], 'hw_en': sp['how_en'],
            'st_wo': sp['without'], 'st_src': sp['src'], 'st_src_en': sp.get('src_en', sp['src']), 'st_date': sp['date'], 'st_game': sp['game']})

# сигналы и тренды из сада: «Показать пример» в шаге «Хочу» (пересобираются при каждой сборке сада)
sys.path.insert(0, str(ROOT / 'scripts' / 'opros'))
import garden_signals  # noqa: E402
_gsig = garden_signals.collect(ROOT)
for _k, _ov in neutral['garden'].items():
    if _k in _gsig:
        _gsig[_k].update(_ov)
_gmap = garden_signals.manual(ROOT, _gsig)
_gmap = garden_signals.auto(src, _gsig, _gmap)
# текст для лабы из шапки сигнала (lab_ru / lab_en) важнее заголовка: там страна не называется
for _k, _s in _gsig.items():
    if _s.get('lab_ru'):
        _s['t_ru'], _s['d_ru'] = _s['lab_ru'], ''
    if _s.get('lab_en'):
        _s['t_en'], _s['d_en'] = _s['lab_en'], ''
_GEO = re.compile(r"__GEO__")
_skip = sorted(k for k, x in _gsig.items() if k not in neutral['garden'] and not x.get('lab_ru') and _GEO.search(x['t_ru'] + ' ' + (x['d_ru'] or '')))
if _skip:
    print('без lab_ru и со страной в тексте, в лабу не попали:', ', '.join(_skip))
_gmap = {c: [g for g in ids if g not in _skip] for c, ids in _gmap.items()}
for sp_ in spheres:
    for sb_ in sp_['subs']:
        for v_ in sb_['v']:
            v_['gx'] = [{k: _gsig[g][k] for k in ('t_ru', 't_en', 'd_ru', 'd_en', 'u_ru', 'u_en', 'src', 'date', 'kind')} for g in _gmap.get(v_['id'], [])]

# ценности: про саму ценность и примеры с игр из Полотна будущего
import os
values = json.loads((ROOT / 'scripts/opros/values.json').read_text())
pol = json.loads((ROOT / 'quartz/static/polotno/data.json').read_text())
pq = {q['id']: q for q in pol['q']}
en_files = {f[:-3] for f in os.listdir(ROOT / 'content/en/future-canvas')}
PSPH = {'Работа': 'rabota', 'Здоровье': 'zdorovye', 'Учёба': 'obrazovanie', 'Деньги': 'finansy', 'Смысл и творчество': 'smysl',
        'Общество': 'sreda', 'Семья и дети': 'semya', 'Отношения': 'semya', 'Дом и среда': 'sreda', 'Внимание и информация': 'smysl', 'Отдых и впечатления': 'byt'}
vals_out = {}
for k, v in values.items():
    exs = []
    for qid, w in v['ex']:
        q = pq[qid]; a = q['w'][w]
        se = re.sub(r'[^a-z0-9]+', '-', q['ask_en'].lower()).strip('-')
        exs.append({'w': w, 'sp': PSPH.get(q['sphere'], ''), 'q_ru': q['ask'], 'q_en': q['ask_en'],
                    'one_ru': a['one'], 'one_en': a.get('one_en', ''), 'quote_ru': a.get('quote', '').strip('«»'), 'quote_en': a.get('quote_en', '').strip('“”«»'),
                    'step_ru': a.get('step', ''), 'step_en': a.get('step_en', ''),
                    'src': f"https://futuredecoder.org/polotno/{q['slug']}", 'src_en': f"https://futuredecoder.org/en/future-canvas/{se}" if se in en_files else f"https://futuredecoder.org/polotno/{q['slug']}"})
    vals_out[k] = {'ru': v['ru'], 'en': v['en'], 'ex': exs}

# с игр: ответы Полотна будущего в том же мире и той же сфере, что карточка (обновляются вместе с quartz/static/polotno/data.json)
PSPH_LAB = {'Работа': 'Работа', 'Здоровье': 'Здоровье', 'Учёба': 'Образование', 'Деньги': 'Финансы',
            'Смысл и творчество': 'Ценности, смысл и сообщество', 'Внимание и информация': 'Ценности, смысл и сообщество',
            'Общество': 'Место жизни и общественная среда', 'Семья и дети': 'Близкие отношения и семья', 'Отношения': 'Близкие отношения и семья',
            'Дом и среда': 'Быт, потребление и отдых', 'Отдых и впечатления': 'Быт, потребление и отдых'}
_card = {c['id']: c for c in src}
_gm_n = 0
for sp_ in spheres:
    for sb_ in sp_['subs']:
        for v_ in sb_['v']:
            c = _card[v_['id']]
            cw = garden_signals.words(' '.join([c['sub'], c['name'], c['situation']]))
            cand = []
            for q in pol['q']:
                if PSPH_LAB.get(q['sphere']) != c['sphere'] or c['sc'] not in q['w']:
                    continue
                a_ = q['w'][c['sc']]
                sc_ = len(cw & garden_signals.words(' '.join([q['ask'], q['q'], a_.get('one', ''), a_.get('dev', '')])))
                if sc_ >= 1:
                    cand.append((sc_, q, a_))
            cand.sort(key=lambda x: -x[0])
            v_['gm'] = [{'q_ru': q['ask'], 'q_en': q.get('ask_en', ''), 'one_ru': a_.get('one', ''), 'one_en': a_.get('one_en', ''),
                         'quote_ru': a_.get('quote', ''), 'quote_en': a_.get('quote_en', ''),
                         'u_ru': f"https://futuredecoder.org/polotno/{q['slug']}",
                         'u_en': f"https://futuredecoder.org/en/future-canvas/{q['slug_en']}" if q.get('slug_en') else f"https://futuredecoder.org/polotno/{q['slug']}"}
                        for _, q, a_ in cand[:2]]
            _gm_n += bool(v_['gm'])
print('карточек с ответами с игр:', _gm_n)

# проверка: в текстах лабы не должно остаться стран и городов (новые сигналы поправить в scripts/opros/neutral.json)
_GEO = re.compile(r"(Япон|Кита|Кор[её]|Сингапур|Инди[яиюей]|индийск|США|Америк|американ|Канад|Мексик|Бразил|Аргентин|Чили|Колумб|Европ|европ|Герман|немец|немецк|Франц|франц|Итал|Испан|испан|Португал|Нидерланд|Голланд|нидерланд|голланд|Бельги|Швейцар|Швец|швед|Норвег|норвеж|Финлянд|финск|Дани[яиюей]|датск|Эстон|Латви|Литв|Польш|польск|Чехи|Австри|Британ|британ|Англи|английск|Лондон|Ирланд|Шотланд|Австрал|Зеланди|Израил|ОАЭ|Дуба|Сауд|Катар|Африк|Кени|Нигери|Руанд|Египт|Турци|Росси|россий|Москв|Петербург|Казахстан|Узбек|Вьетнам|Таиланд|Индонез|Филиппин|Малайзи|Тайван|Гонконг|Токио|Сеул|Пекин|Шанхай|Шэньчжэнь|Нью-Йорк|Калифорни|Техас|Сан-Франциско|Париж|Берлин|Амстердам|Барселон|Мадрид|Валенси|Копенгаген|Стокгольм|Хельсинки|Цюрих|Женев|китайск|японск|корейск|Эстони|Исланд|Бутан|Уругва|Перу|Колорадо|Нью|Сингапурск|Бостон|Чикаго|Лос-Андж|Сиэтл|Вашингтон|Онтарио|Квебек|Мельбурн|Сидне|Осак|Киот|Бангалор|Мумба|Дели|Найроби|Лагос|Кейптаун|\bЕС\b|Мосбирж|россиян|Госуслуг|Иллинойс|Ташкент|штатах)")
_skip = sorted(k for k, x in _gsig.items() if k not in neutral['garden'] and not x.get('lab_ru') and _GEO.search(x['t_ru'] + ' ' + (x['d_ru'] or '')))
if _skip:
    print('без lab_ru и со страной в тексте, в лабу не попали:', ', '.join(_skip))
_gmap = {c: [g for g in ids if g not in _skip] for c, ids in _gmap.items()}
for sp_ in spheres:
    for sb_ in sp_['subs']:
        for v_ in sb_['v']:
            v_['gx'] = [{k: _gsig[g][k] for k in ('t_ru', 't_en', 'd_ru', 'd_en', 'u_ru', 'u_en', 'src', 'date', 'kind')} for g in _gmap.get(v_['id'], [])]
print('сигналы сада:', len(_gsig), '· карточек с примерами из сада:', sum(1 for x in _gmap.values() if x))

# ценности: про саму ценность и примеры с игр из Полотна будущего
import os
values = json.loads((ROOT / 'scripts/opros/values.json').read_text())
pol = json.loads((ROOT / 'quartz/static/polotno/data.json').read_text())
pq = {q['id']: q for q in pol['q']}
en_files = {f[:-3] for f in os.listdir(ROOT / 'content/en/future-canvas')}
PSPH = {'Работа': 'rabota', 'Здоровье': 'zdorovye', 'Учёба': 'obrazovanie', 'Деньги': 'finansy', 'Смысл и творчество': 'smysl',
        'Общество': 'sreda', 'Семья и дети': 'semya', 'Отношения': 'semya', 'Дом и среда': 'sreda', 'Внимание и информация': 'smysl', 'Отдых и впечатления': 'byt'}
vals_out = {}
for k, v in values.items():
    exs = []
    for qid, w in v['ex']:
        q = pq[qid]; a = q['w'][w]
        se = re.sub(r'[^a-z0-9]+', '-', q['ask_en'].lower()).strip('-')
        exs.append({'w': w, 'sp': PSPH.get(q['sphere'], ''), 'q_ru': q['ask'], 'q_en': q['ask_en'],
                    'one_ru': a['one'], 'one_en': a.get('one_en', ''), 'quote_ru': a.get('quote', '').strip('«»'), 'quote_en': a.get('quote_en', '').strip('“”«»'),
                    'step_ru': a.get('step', ''), 'step_en': a.get('step_en', ''),
                    'src': f"https://futuredecoder.org/polotno/{q['slug']}", 'src_en': f"https://futuredecoder.org/en/future-canvas/{se}" if se in en_files else f"https://futuredecoder.org/polotno/{q['slug']}"})
    vals_out[k] = {'ru': v['ru'], 'en': v['en'], 'ex': exs}

# проверка: в текстах лабы не должно остаться стран и городов (новые сигналы поправить в scripts/opros/neutral.json)
_GEO = re.compile(r"(Япон|Кита|Кор[её]|Сингапур|Инди[яиюей]|индийск|США|Америк|американ|Канад|Мексик|Бразил|Аргентин|Чили|Колумб|Европ|европ|Герман|немец|немецк|Франц|франц|Итал|Испан|испан|Португал|Нидерланд|Голланд|нидерланд|голланд|Бельги|Швейцар|Швец|швед|Норвег|норвеж|Финлянд|финск|Дани[яиюей]|датск|Эстон|Латви|Литв|Польш|польск|Чехи|Австри|Британ|британ|Англи|английск|Лондон|Ирланд|Шотланд|Австрал|Зеланди|Израил|ОАЭ|Дуба|Сауд|Катар|Африк|Кени|Нигери|Руанд|Египт|Турци|Росси|россий|Москв|Петербург|Казахстан|Узбек|Вьетнам|Таиланд|Индонез|Филиппин|Малайзи|Тайван|Гонконг|Токио|Сеул|Пекин|Шанхай|Шэньчжэнь|Нью-Йорк|Калифорни|Техас|Сан-Франциско|Париж|Берлин|Амстердам|Барселон|Мадрид|Валенси|Копенгаген|Стокгольм|Хельсинки|Цюрих|Женев|китайск|японск|корейск|Эстони|Исланд|Бутан|Уругва|Перу|Колорадо|Нью|Сингапурск|Бостон|Чикаго|Лос-Андж|Сиэтл|Вашингтон|Онтарио|Квебек|Мельбурн|Сидне|Осак|Киот|Бангалор|Мумба|Дели|Найроби|Лагос|Кейптаун|\bЕС\b|Мосбирж|россиян|Госуслуг|Иллинойс|Ташкент|штатах)")
_left = sorted({v['id'] for sp_ in spheres for sb_ in sp_['subs'] for v in sb_['v']
                if _GEO.search(v.get('g_ru', '')) or any(_GEO.search((g.get('t_ru') or '') + ' ' + (g.get('d_ru') or '')) for g in v.get('gx', []))})
if _left:
    print('ВНИМАНИЕ: в сигналах осталась география, поправить в scripts/opros/neutral.json:', ', '.join(_left))
# Онлайн-лаборатория закрыта: живёт по секретному адресу /static/<LAB_PATH>/.
# LAB_PATH задаётся секретом GitHub Actions (репозиторий публичный, в коде адреса нет).
# Без него (локально) страницы собираются в private/opros/, на сайт не попадают.
LAB_PATH = os.environ.get('LAB_PATH', '').strip().strip('/')
OUT_DIR = ROOT / 'quartz/static' / LAB_PATH if LAB_PATH else ROOT / 'private/opros'
OUT_DIR.mkdir(parents=True, exist_ok=True)
(OUT_DIR / 'en').mkdir(exist_ok=True)
out = OUT_DIR / 'data.json'
tales = json.loads((ROOT / 'scripts/opros/tales.json').read_text())
out.write_text(json.dumps({'spheres': spheres, 'vals': vals_out, 'tales': tales}, ensure_ascii=False, separators=(',', ':')))
n = sum(len(x['subs']) for x in spheres)
print(f'{out.name}: {len(spheres)} сфер, {n} подсфер, {len(src)} вариантов, историй {sum(1 for k in stories if k in {c["id"] for c in src})}, {out.stat().st_size//1024} КБ')

# --- страницы RU и EN из одного шаблона ---
tpl = (ROOT / 'scripts/opros/template.html').read_text()
PAGES = {
    'ru': dict(LANG='ru', PATH='', TITLE='Как сейчас и каким хочу',
               DESC='Анонимный опросник по сферам жизни: выбери сферы, отметь, что есть и что хочешь, и собери свой образ будущего. Ответы не уходят с устройства.',
               BRAND='Декодер Будущего', HOME='/', NAVLABEL='Разделы', T_START='Сферы', T_RUN='Опрос', T_RESULT='Итог', T_LAB='Дальше',
               OTHER='en/', OTHERLANG='en', OTHERLABEL='EN', DATA='data.json', LAB='/sotrudnichestvo',
               REDIRECT='if(/[?&]lang=en\\b/.test(location.search)){location.replace("en/"+location.hash)}',
               FOOTER='Варианты взяты из <a href="/chetyre-mira/sfery/">сфер жизни</a> метода «Декодер Будущего». Ответы хранятся только в этом браузере.'),
    'en': dict(LANG='en', PATH='en/', TITLE='Now and wanted',
               DESC='An anonymous questionnaire on life spheres: pick spheres, mark what you have and what you want, and build your image of the future. Answers never leave your device.',
               BRAND='Future Decoder', HOME='/en/', NAVLABEL='Sections', T_START='Spheres', T_RUN='Questionnaire', T_RESULT='Result', T_LAB='Next',
               OTHER='../', OTHERLANG='ru', OTHERLABEL='RU', DATA='../data.json', LAB='/en/work-with-me',
               REDIRECT='',
               FOOTER='Options come from the <a href="/en/four-worlds/life-spheres/">life spheres</a> of the Future Decoder method. Answers are kept only in this browser.'),
}
for lang, kv in PAGES.items():
    html = tpl
    for k, v in kv.items():
        html = html.replace('{{' + k + '}}', v)
    assert '{{' not in html, lang
    dst = OUT_DIR / ('index.html' if lang == 'ru' else 'en/index.html')
    dst.write_text(html)
    print(dst.relative_to(ROOT) if not LAB_PATH else f'static/<секрет>/{dst.relative_to(OUT_DIR)}')
