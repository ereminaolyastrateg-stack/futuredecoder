"""Сигналы и тренды из сада для кнопки «Показать пример» в онлайн-лаборатории.

Читает все заметки с тегом тип/сигнал или тип/тренд в content/ (RU), берёт их английские версии,
и для каждой из 132 карточек сфер подбирает до трёх самых близких: тот же мир (сценарий) и та же сфера,
потом по совпадению слов, свежие выше. Запускается из build.py, поэтому новые сигналы
попадают в лабораторию при каждой сборке сада.
"""
import re, yaml
from pathlib import Path

SPH_TAG = {'образование': 'Образование', 'работа': 'Работа', 'финансы': 'Финансы', 'здоровье': 'Здоровье',
           'семья': 'Близкие отношения и семья', 'смысл': 'Ценности, смысл и сообщество',
           'среда': 'Место жизни и общественная среда', 'быт': 'Быт, потребление и отдых'}
STOP = set('которые который которая потому только может могут через между сейчас будет будут более также после всего своих своей свою этого этой этот чтобы когда никто'.split())

def front(p):
    t = p.read_text()
    if not t.startswith('---'):
        return None, t
    _, fm, body = t.split('---', 2)
    try:
        return yaml.safe_load(fm) or {}, body
    except Exception:
        return None, body

def words(s):
    return {w[:6] for w in re.findall(r'[а-яёa-z]{5,}', (s or '').lower()) if w not in STOP}

def collect(root):
    out = {}
    for p in (root / 'content').rglob('*.md'):
        if '/en/' in str(p) or p.name == 'index.md':
            continue
        fm, body = front(p)
        if not fm:
            continue
        tags = fm.get('tags') or []
        if not any(t in ('тип/сигнал', 'тип/тренд') for t in tags):
            continue
        slug = '/' + str(p.relative_to(root / 'content'))[:-3]
        sc = fm.get('scenario') or next((t.split('/')[1] for t in tags if t.startswith('сценарий/')), '')
        sph = set(fm.get('life_domains') or []) | {SPH_TAG[t.split('/')[1]] for t in tags if t.startswith('сфера/') and t.split('/')[1] in SPH_TAG}
        src = re.search(r'https?://[^\s)\]>"]+', body)
        tr = (fm.get('translations') or {}).get('en', '')
        en = {}
        if tr:
            ep = root / 'content' / (tr.strip('/') + '.md')
            if ep.exists():
                efm, _ = front(ep)
                en = efm or {}
        date = str(fm.get('added') or fm.get('date') or fm.get('created') or '')
        out[fm.get('signal_id') or slug] = {
            't_ru': fm.get('title', ''), 'd_ru': fm.get('description', ''), 'u_ru': slug,
            't_en': en.get('title', ''), 'd_en': en.get('description', ''), 'u_en': tr,
            'w': sc, 'sp': sorted(sph), 'y': str(fm.get('year') or ''), 'date': date,
            'src': src.group(0) if src else '', 'kind': 'trend' if 'тип/тренд' in tags else 'signal',
            'cards': list(fm.get('cards') or []),
            'lab_ru': fm.get('lab_ru', ''), 'lab_en': en.get('lab_en', '') or fm.get('lab_en', ''),
            'geo': str(fm.get('geography') or ''),
            '_w': words(' '.join([fm.get('title', ''), fm.get('description', ''), ' '.join(fm.get('themes') or []), ' '.join(fm.get('industries') or [])])),
        }
    return out

def match(cards, sigs, k=3):
    res = {}
    for c in cards:
        cw = words(' '.join([c['sub'], c['name'], c['situation']]))
        cand = []
        for sid, s in sigs.items():
            if c['sphere'] not in s['sp']:
                continue
            if s['w'] and s['w'] != c['sc']:
                continue
            score = len(cw & s['_w']) + (1 if s['w'] == c['sc'] else 0)
            if len(cw & s["_w"]) >= 2:
                cand.append((score, s['date'], sid))
        cand.sort(key=lambda x: (-x[0], x[1]), reverse=False)
        cand.sort(key=lambda x: (x[0], x[1]), reverse=True)
        if cand:
            res[c['id']] = [sid for _, _, sid in cand[:k]]
    return res


def manual(root, sigs):
    """Ручная привязка: scripts/opros/signal_cards.json (карточка → сигналы) плюс поле cards: в шапке сигнала."""
    import json
    m = json.loads((root / 'scripts/opros/signal_cards.json').read_text())
    for sid, s in sigs.items():
        for cid in s.get('cards', []):
            m.setdefault(cid, [])
            if sid not in m[cid]:
                m[cid].append(sid)
    return {cid: [x for x in ids if x in sigs] for cid, ids in m.items()}


def auto(cards, sigs, m, k=3):
    """Автопривязка сигналов, которых нет ни в signal_cards.json, ни в поле cards:.
    Тот же мир и та же сфера, что у карточки, и хотя бы два общих слова с подсферой, названием или ситуацией.
    Так новый сигнал попадает в лабораторию сам, без ручной разметки."""
    placed = {x for ids in m.values() for x in ids}
    free = {sid: s for sid, s in sigs.items() if sid not in placed}
    for cid, ids in match(cards, free, k).items():
        cur = m.setdefault(cid, [])
        for sid in ids:
            if sid not in cur and len(cur) < 4:
                cur.append(sid)
    return m
