#!/usr/bin/env python3
"""Собирает подборку «Сигналы: доверие, декабрь 2026» (RU + EN) тем же шаблоном, что и ноябрь.

python3 scripts/signals/build_2026_12.py
Данные: scripts/signals/data_2026_12.py
Результат:
  content/materialy/signaly/2026-12/index.md + sig-2026-NNN.md        (RU)
  content/en/materials/signals/2026-dec/index.md + sig-2026-NNN.md    (EN)
  content/materialy/trendy/tr-2026-12-NN.md, content/en/materials/trends/tr-2026-12-NN.md
Номера сигналов продолжают ноябрьские. Повторный запуск перезаписывает эти файлы целиком.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_2026 as B
import data_2026_12 as D

FIRST = 51          # SIG-2026-051 — следующий после ноябрьских
TODAY = '2026-12-05'

B.D = D
B.TODAY = TODAY
B.tr_id = lambda k: f'TR-2026-12-{k:02d}'
B.MT_NOTES['ru'].update({44: 'materialy/makrotrendy/obshchestvennoe-doverie', 76: 'materialy/makrotrendy/cifrovye-soobshchestva'})
B.MT_NOTES['en'].update({44: 'en/materials/macrotrends/public-trust', 76: 'en/materials/macrotrends/digital-communities'})
B.L['ru'].update(dir='content/materialy/signaly/2026-12', url='materialy/signaly/2026-12', hub='content/materialy/signaly/2026-12/index.md',
                 hub_url='materialy/signaly/2026-12/index', hubname='Сигналы: доверие, декабрь 2026')
B.L['en'].update(dir='content/en/materials/signals/2026-dec', url='en/materials/signals/2026-dec', hub='content/en/materials/signals/2026-dec/index.md',
                 hub_url='en/materials/signals/2026-dec/index', hubname='Signals: trust, December 2026')
B.TR['ru'].update(period_v='декабрь 2026')
B.TR['en'].update(period_v='December 2026')

NAME_EN = dict(zip([x[4] for x in D.S], D.NAMES_EN))
assert len(NAME_EN) == len(D.S)
SIGS = []
for n, s in enumerate(sorted(D.S, key=lambda x: (x[0], ['ЦС', 'ЦЗ', 'ДС', 'ДЗ'].index(x[1]))), FIRST):
    SIGS.append(dict(zip(['trend', 'sc', 'src', 'year', 'name_ru', 't_ru', 't_en', 'd_ru', 'd_en', 'w_ru', 'w_en', 'url', 'g_ru', 'g_en'], s),
                     id=f'SIG-2026-{n:03d}', name_en=NAME_EN[s[4]]))
B.SIGS = SIGS
B.by_trend = {}
for s in SIGS:
    B.by_trend.setdefault(s['trend'], []).append(s)


def hub(lang):
    ru = lang == 'ru'; c = B.L[lang]; yq = B.yq
    other = B.L['en' if ru else 'ru']
    fm = ['---', f"title: {yq(c['hubname'])}",
          f"seoTitle: {yq('Фронтирные сигналы декабря 2026: кому мы будем доверять' if ru else 'Frontier signals, December 2026: whom will we trust')}",
          f"description: {yq(f'{len(SIGS)} фронтирных сигналов декабря 2026 года о доверии: кто теперь ручается, что другому можно верить — система, общая норма, сам человек или свои люди.' if ru else f'{len(SIGS)} frontier signals from December 2026 about trust: who now vouches that another can be trusted — a system, a shared norm, the person themselves or their own people.')}",
          f'lang: {lang}', 'translations:', f"  ru: /{B.L['ru']['url']}/", f"  en: /{B.L['en']['url']}/", 'tags:',
          f"  - {'тип/обзор' if ru else 'type/overview'}", f"  - {c['t'][5]}", f'  - {"макротренд/mt-044" if ru else "macrotrend/mt-044"}',
          f'created: {TODAY}', f'updated: {TODAY}', '---', '']
    if ru:
        intro = [f'В этой подборке — {len(SIGS)} фронтирных сигналов о доверии. Мы искали их после игры 5 декабря 2026 года, где обсуждали, как люди могут доверять друг другу без контроля и посредников.', '',
                 'Главный вопрос: если верить «по умолчанию» больше не получается, кто теперь ручается, что другому можно верить? В мире автоматизации (ЦС) — система: рейтинг, проверка, ИИ. В мире принадлежности (ЦЗ) — общая норма, закон, школа. В мире автономии (ДС) — сам человек и его правила. В мире соучастия (ДЗ) — свои люди и общее дело.', '',
                 f'Сигналы собраны в тренд [[{c["tr_url"]}/tr-2026-12-01|«Кто ручается: доверие ищет новую опору»]] и в карточки макротренда [[materialy/makrotrendy/obshchestvennoe-doverie|«Общественное доверие»]].', '',
                 'Фронтирный значит: новое (2025–2026), удивляет и опирается на конкретный факт с первоисточником. Распределение по мирам — наше прочтение, его можно оспорить.', '',
                 '> Каждый сигнал — отдельная заметка. Ниже каталог: ищите и фильтруйте по миру, сфере, теме и макротренду.', '',
                 f'Обзор на английском: [[{other["hub_url"]}|{other["hubname"]}]].', '']
    else:
        intro = [f'This collection holds {len(SIGS)} frontier signals about trust. We looked for them after the game on 5 December 2026, which discussed how people can trust each other without control or intermediaries.', '',
                 'The key question: if trusting by default no longer works, who now vouches that another can be trusted? In the automation world (CS) it is a system: ratings, checks, AI. In the belonging world (CE) it is a shared norm, the law, school. In the autonomy world (DS) it is the person and their own rules. In the participation world (DE) it is one’s own people and shared work.', '',
                 f'The signals form the trend [[{c["tr_url"]}/tr-2026-12-01|“Who vouches: trust looks for a new footing”]] and feed the macrotrend cards [[en/materials/macrotrends/public-trust|“Public trust”]].', '',
                 'Frontier means new (2025–2026), surprising and resting on a concrete fact with a primary source. Assigning signals to worlds is our reading and can be challenged.', '',
                 '> Each signal is a separate note. Below is the catalog: search and filter by world, life domain, theme and macrotrend.', '',
                 f'This overview in Russian: [[{other["hub_url"]}|{other["hubname"]}]].', '']
    return '\n'.join(fm + intro)


if __name__ == '__main__':
    for lang in ('ru', 'en'):
        c = B.L[lang]
        os.makedirs(os.path.join(B.REPO, c['dir']), exist_ok=True)
        for s in SIGS:
            open(os.path.join(B.REPO, c['dir'], s['id'].lower() + '.md'), 'w', encoding='utf-8').write(B.note(s, lang))
        for k in D.TRENDS:
            open(os.path.join(B.REPO, c['tr_dir'], B.tr_id(k).lower() + '.md'), 'w', encoding='utf-8').write(B.trend_card(k, lang))
        open(os.path.join(B.REPO, c['hub']), 'w', encoding='utf-8').write(hub(lang))
        print(lang, len(SIGS), SIGS[0]['id'], '…', SIGS[-1]['id'])
