import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from data1 import M as M1
from data2 import M as M2

M = M1 + M2
BY = {m["id"]: m for m in M}
ORDER = ["triangle","scan","drivers","pace","seven","cla","fivewhy","uncert","enablers","cross","scenarios",
         "threeh","vision","reimagine","wheel","wind","premortem","tows","backcast","signpost","memory","delphi","ma"]
assert sorted(ORDER) == sorted(BY), set(ORDER) ^ set(BY)

GROUPS = {
 "scan": ("Сканирование", "Scanning", "сканирование", "scanning"),
 "assume": ("Допущения и глубина", "Assumptions and depth", "допущения", "assumptions"),
 "uncert": ("Неопределённость и сценарии", "Uncertainty and scenarios", "неопределённость", "uncertainty"),
 "prefer": ("Желаемое будущее", "Preferred future", "желаемое-будущее", "preferred-future"),
 "design": ("Проектирование", "Design", "проектирование", "design"),
 "test": ("Проверка решений", "Stress-testing", "проверка-решений", "stress-testing"),
 "path": ("Путь и наблюдение", "Pathways and monitoring", "путь-и-наблюдение", "pathways"),
 "collective": ("Коллективный разум", "Collective intelligence", "коллективный-разум", "collective-intelligence"),
}
STEPS = {0: ("—", "—", None, None), 1: ("1. Смотрю", "1. Look", "смотрю", "look"), 2: ("2. Расширяю", "2. Expand", "расширяю", "expand"),
         3: ("3. Нахожу", "3. Find", "нахожу", "find"), 4: ("4. Собираю", "4. Assemble", "собираю", "assemble"), 5: ("5. Проверяю", "5. Check", "проверяю", "check")}
TOOLKIT = {"backcast","cla","cross","delphi","drivers","enablers","triangle","wheel","scan","pace","reimagine","scenarios","signpost","seven","threeh","uncert","vision","wind"}
FFK = "https://github.com/H3AILab/Futures-Friction-Kit"
LIC = "https://creativecommons.org/licenses/by-nc/4.0/"
DATE = "2026-12-11"

def q(s):
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"') + '"'

def ru_path(m): return f"theory/metody/{m['ru']}"
def en_path(m): return f"en/theory/methods/{m['en']}"

def card(m, lang):
    ru = lang == "ru"
    g = GROUPS[m["group"]]; st = STEPS[m["step"]]
    title = m["t_ru"] if ru else m["t_en"]
    ess = m["ess_ru"] if ru else m["ess_en"]
    desc = (f"{ess}. Метод работы с будущим: когда брать, как работает и как связать с четырьмя мирами Декодера."
            if ru else f"{ess}. A futures method: when to use it, how it works and how it connects to the Decoder's four worlds.")
    seo = (f"{title} — метод работы с будущим" if ru else f"{title} — a futures method")
    tags = (["тип/метод", f"метод/{g[2]}"] + ([f"шаг/{st[2]}"] if st[2] else []) + [f"персона/{p}" for p in m["persons_ru"]] + ["раздел/теория"]) if ru else \
           (["type/method", f"method/{g[3]}"] + ([f"step/{st[3]}"] if st[3] else []) + [f"person/{p}" for p in m["persons_en"]] + ["section/theory"])
    fm = ["---", f"title: {q(title)}", f"seoTitle: {q(seo)}", f"description: {q(desc)}", f"lang: {lang}",
          "translations:", f"  ru: /{ru_path(m)}", f"  en: /{en_path(m)}",
          f"method_order: {ORDER.index(m['id']) + 1}",
          f"method_group: {q(g[0] if ru else g[1])}",
          f"lab_step: {q(st[0] if ru else st[1])}",
          f"author: {q(m['author_ru'] if ru else m['author_en'])}",
          f"essence: {q(ess)}",
          f"use_when: {q(m['use_ru'] if ru else m['use_en'])}",
          "depends_on:"] + [f"  - {(ru_path(BY[r]) if ru else en_path(BY[r]))}" for r in m["rel"][:2]] + \
         ["tags:"] + [f"  - {t}" for t in tags] + [f"date: {DATE}", f"updated: {DATE}", "---", ""]
    L = []
    L.append(f"*{m['short_ru'] if ru else m['short_en']}*\n")
    L.append(f"**{'Автор метода' if ru else 'Method author'}:** {m['author_ru'] if ru else m['author_en']}  ")
    L.append(f"**{'Группа' if ru else 'Group'}:** {g[0] if ru else g[1]}" + (f" · **{'Шаг лаборатории' if ru else 'Lab step'}:** {st[0] if ru else st[1]}" if m['step'] else "") + "\n")
    L.append("## " + ("Когда брать" if ru else "When to use it") + "\n")
    L += [f"- {x}" for x in (m["when_ru"] if ru else m["when_en"])] + [""]
    L.append("## " + ("Как работает" if ru else "How it works") + "\n")
    L += [f"{i}. {x}" for i, x in enumerate(m["steps_ru"] if ru else m["steps_en"], 1)] + [""]
    L.append("## " + ("Что получится в конце" if ru else "What you get at the end") + "\n")
    L.append((m["res_ru"] if ru else m["res_en"]) + "\n")
    L.append("## " + ("Вопросы, с которых можно начать" if ru else "Questions to start with") + "\n")
    L += [f"- {x}" for x in (m["q_ru"] if ru else m["q_en"])] + [""]
    L.append("## " + ("Как это связано с Декодером" if ru else "How it connects to the Decoder") + "\n")
    L.append(("*Наше прочтение.* " if ru else "*Our reading.* ") + (m["dec_ru"] if ru else m["dec_en"]) + "\n")
    L.append("## " + ("Источники" if ru else "Sources") + "\n")
    L += [f"- {s}" for s in m["src"]]
    if m["id"] in TOOLKIT:
        L.append("- Copenhagen Institute for Futures Studies (2026). *Toolkit for Applied Strategic Foresight*.")
    if ru:
        L.append(f"\nКарточка написана нашими словами по материалам [Futures Friction Kit]({FFK}) (CIFS, AI Medialab Denmark, 2026), лицензия [CC BY-NC 4.0]({LIC}). Мы сократили и пересказали описание метода и добавили связь с методом «Декодер Будущего». Это не официальный материал CIFS.\n")
    else:
        L.append(f"\nThis card is written in our own words from the [Futures Friction Kit]({FFK}) (CIFS, AI Medialab Denmark, 2026), licence [CC BY-NC 4.0]({LIC}). We shortened and retold the method description and added a link to the Future Decoder method. This is not official CIFS material.\n")
    L.append("## " + ("Связи" if ru else "Connections") + "\n")
    for r in m["rel"]:
        o = BY[r]
        L.append(f"- [[{ru_path(o) if ru else en_path(o)}|{o['t_ru'] if ru else o['t_en']}]] — {(o['ess_ru'] if ru else o['ess_en']).lower()[0] + (o['ess_ru'] if ru else o['ess_en'])[1:]}.")
    if ru:
        L.append("- [[chetyre-mira/index|Четыре мира]] — четыре логики, в которых мы проверяем любой метод.")
        if m["step"]: L.append("- [[laboratoriya|Лаборатория «Архитектура человека»]] — где метод используется в программе.")
        L.append("- [[theory/metody/index|Все методы работы с будущим]] — каталог с фильтрами.")
    else:
        L.append("- [[en/four-worlds/index|Four worlds]] — the four logics in which we test any method.")
        if m["step"]: L.append("- [[en/lab|The Architecture of a Person lab]] — where the method is used in the programme.")
        L.append("- [[en/theory/methods/index|All futures methods]] — a catalogue with filters.")
    return "\n".join(fm) + "\n".join(L) + "\n"

def main(root):
    for m in M:
        for lang in ("ru", "en"):
            p = os.path.join(root, (ru_path(m) if lang == "ru" else en_path(m)) + ".md")
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, "w", encoding="utf-8").write(card(m, lang))
    print(len(M) * 2, "files")

if __name__ == "__main__":
    main(sys.argv[1])
