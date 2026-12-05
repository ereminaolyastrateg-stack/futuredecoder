#!/usr/bin/env python3
"""Пересобирает указатели макротрендов (RU и EN): в шапку страницы кладётся свод 82 макротрендов,
из него компонент CardCatalog (вид mt82) строит каталог с фильтрами.

python3 scripts/macrotrends/build_index.py
Данные: mt82_ru.json (названия и короткие описания из листа «82 макротренда», Future_Decoder_ИТОГ_2026_v10),
mt82_en.py (английские названия, описания и тематические группы).
Ссылки на карточки и число сигналов компонент находит сам — по macrotrend_id и полю macrotrends у сигналов.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from mt82_en import EN, GROUPS
REPO = os.path.abspath(os.path.join(HERE, '../..'))
TODAY = '2026-12-05'
RU = json.load(open(os.path.join(HERE, 'mt82_ru.json'), encoding='utf-8'))
assert len(RU) == 82 and set(EN) == set(range(1, 83))

def yq(s):
    return '"' + str(s).replace('\\', '\\\\').replace('"', '\\"') + '"'

def page(lang):
    ru = lang == 'ru'
    items = []
    for x in RU:
        g, name_en, short_en = EN[x['n']]
        items += [f"  - n: {x['n']}", f"    name: {yq(x['name'] if ru else name_en)}",
                  f"    short: {yq(x['short'] if ru else short_en)}", f"    group: {yq(GROUPS[g][0 if ru else 1])}"]
    if ru:
        fm = ['---', 'title: Макротренды', 'seoTitle: Свод 82 макротрендов — Декодер Будущего',
              'description: Свод 82 макротрендов Декодера будущего — больших сил изменений — и то, как каждая проявляется в четырёх мирах. Каталог с поиском и фильтрами, карточки по мирам со сценами 2035 года, сигналами и выводами игр.',
              'lang: ru', 'translations:', '  ru: /materialy/makrotrendy/', '  en: /en/materials/macrotrends/', 'tags:', '  - тип/указатель',
              'date: 2026-11-17', f'updated: {TODAY}', 'mt82:'] + items + ['---', '']
        body = ['*Макротренд — большая сила изменений. Это свод из 82 макротрендов, с которым мы работаем в Декодере будущего. В каждом из четырёх миров макротренд выглядит по-своему, поэтому у разобранного макротренда пять заметок: общая и по одной на каждый мир — со сценой из 2035 года, сигналами и тем, что нашли на играх.*', '',
                'Карточки мы выкладываем постепенно: у макротрендов, которые уже разобраны, в каталоге есть ссылки на миры, у остальных — «скоро». Число сигналов считается по всем подборкам сада, где сигнал размечен этим макротрендом.', '',
                'Что большие институты будущего поменяли в своих трендах в 2026 году — в обзоре [[materialy/makrotrendy/instituty-budushchego-2026|«Институты будущего: что поменяли в 2026 году»]]. Сигналы — в [[materialy/signaly/index|разделе «Сигналы»]].', '']
    else:
        fm = ['---', 'title: Macrotrends', 'seoTitle: The set of 82 macrotrends — Future Decoder',
              'description: The Future Decoder set of 82 macrotrends — big forces of change — and how each shows up in the four worlds. A searchable, filterable catalog, with world cards featuring 2035 scenes, signals and findings from games.',
              'lang: en', 'translations:', '  ru: /materialy/makrotrendy/', '  en: /en/materials/macrotrends/', 'tags:', '  - type/index',
              'date: 2026-11-17', f'updated: {TODAY}', 'mt82:'] + items + ['---', '']
        body = ['*A macrotrend is a big force of change. This is the set of 82 macrotrends we work with in Future Decoder. Each macrotrend looks different in each of the four worlds, so a macrotrend we have worked through has five notes: a general one and one per world, with a scene from 2035, signals and what we found at games.*', '',
                'We publish the cards gradually: macrotrends already worked through have links to their worlds in the catalog, the rest say “soon”. The signal count covers all collections in the garden where a signal is tagged with that macrotrend.', '',
                'What the big futures institutes changed in their trends in 2026 is in the overview [[en/materials/macrotrends/futures-institutes-2026|“Futures institutes: what changed in 2026”]]. Signals are in the [[en/materials/signals/index|Signals section]].', '']
    return '\n'.join(fm + body)

for lang, path in (('ru', 'content/materialy/makrotrendy/index.md'), ('en', 'content/en/materials/macrotrends/index.md')):
    open(os.path.join(REPO, path), 'w', encoding='utf-8').write(page(lang))
    print(lang, path)
