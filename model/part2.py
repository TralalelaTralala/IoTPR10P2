"""
Практична 10.2 (AquaSense, варіант 5): монетизація даних, AARRR, масштабування, фінансування, оцінка вартості.

python model/part2.py      ->  results/*.md, results/*.csv, results/*.png, results/part2.json

Продовжує фінансову модель частини 1 (../IoTPR10/model/model.py): річні показники беруться з ../IoTPR10/results/cashflow.csv.
Гроші - млн грн, якщо не вказано інше; долари - за прогнозним курсом FX.
"""
import csv
import json
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
P1 = ROOT.parent / "IoTPR10" / "results" / "cashflow.csv"
RES = ROOT / "results"
RES.mkdir(exist_ok=True)
M = 1e6
FX = {y: round(42 * 1.04 ** (y - 2027), 1) for y in range(2026, 2041)}      # грн/$: 42 у 2027, +4 %/рік

# ------------------------------------------------------------------------------------------------ частина 1
with open(P1, encoding="utf-8-sig") as f:
    rows = list(csv.reader(f, delimiter=";"))
YEARS = [int(y) for y in rows[0][1:]]
P = {r[0]: [float(x.replace(",", ".")) for x in r[1:]] for r in rows[1:]}
Y = {y: i for i, y in enumerate(YEARS)}


def p1(name, year):
    return P[name][Y[year]]


def fmt(x, d=1):
    return f"{x:,.{d}f}".replace(",", " ")


def table(header, body, right=True):
    out = ["| " + " | ".join(header) + " |", "|" + "|".join(["---"] + (["---:"] if right else ["---"]) * (len(header) - 1)) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in body]
    return "\n".join(out)


OUT = {}
MONTHS_UK = ["січ", "лют", "бер", "кві", "тра", "чер", "лип", "сер", "вер", "жов", "лис", "гру"]
mlabel = lambda y, m: f"{MONTHS_UK[m]} {str(y)[2:]}"  # noqa: E731

# ================================================================================================= 1. Data inventory
INV = [
    # категорія, тип даних, приклади, джерело, частота, чутливість (1-5), цінність (1-5), монетизація, правова підстава, зберігання, GDPR / CCPA
    ("PII", "Облікові записи мешканців", "ПІБ, особовий рахунок, телефон, email, адреса", "білінг водоканалу, застосунок", "при реєстрації", 5, 2,
     "не монетизуються", "договір про послугу (ст. 6(1)(b) GDPR)", "строк договору + 3 р.", "мінімізація, шифрування, право на доступ / виправлення / видалення; CCPA: право знати і видалити"),
    ("PII", "Розташування", "адреса точки обліку, координати лічильника, район", "ГІС водоканалу", "статично", 4, 3,
     "лише як рівень агрегації (район, DMA)", "договір; законний інтерес (мережа)", "строк договору", "адреса + споживання = персональні дані; ділимо лише агрегати >= 10 домогосподарств"),
    ("PII", "Погодинне споживання квартири / будинку", "профіль за годинами, нічна витрата", "розумний лічильник NB-IoT", "щогодини (передача 4 р/добу)", 5, 5,
     "основа всіх продуктів даних - лише після агрегації або зі згодою", "договір (облік); згода (передача страховику)", "24 міс. погодинно, далі добові агрегати", "розкриває присутність людей, звички: DPIA (ст. 35 GDPR), згода на передачу, opt-out; CCPA: opt-out of sale"),
    ("PII", "Поведінка в застосунку", "входи, перегляди, реакції на сповіщення, налаштування", "застосунок, портал", "події", 3, 3,
     "покращення продукту, не продається", "законний інтерес / згода на аналітику", "13 міс.", "cookie / tracking consent; псевдонімізація ідентифікатора"),
    ("PII", "Платежі і заборгованість", "оплати підписки і розстрочки, борги", "білінг", "щомісяця", 5, 2,
     "не монетизується", "договір, закон (бухоблік)", "згідно з бухгалтерським законодавством", "обмежений доступ, без передачі третім особам"),
    ("Anonymized", "Агреговані профілі попиту", "погодинний попит району / типу будівлі, сезонність", "агрегація погодинних даних", "щодоби", 2, 4,
     "Urban Demand Insights, дослідження", "агреговані дані поза сферою GDPR (Recital 26), якщо анонімізація незворотна", "без обмеження", "k-анонімність >= 10, шум диференційної приватності, перевірка на повторну ідентифікацію"),
    ("Anonymized", "Бенчмарки водоканалів", "NRW, ILI, втрати на км мережі, споживання на мешканця", "водний баланс клієнтів", "щомісяця", 2, 5,
     "Network Intelligence, звіти", "згода водоканалу в договорі", "без обмеження", "дані юросіб, не персональні; NDA, згода на порівняння"),
    ("Anonymized", "Статистика протікань", "частота і тривалість протікань за типом / віком будівлі", "сповіщення про протікання", "щомісяця", 2, 5,
     "AquaRisk для страховиків (агреговано)", "агреговані дані", "без обмеження", "лише агрегати >= 10 будівель"),
    ("Telemetry", "Технічні метрики лічильників", "заряд батареї, RSSI / RSRP, кількість повторних передач", "лічильники NB-IoT", "щодоби", 1, 3,
     "звіти покриття для операторів зв'язку, якість для виробників", "законний інтерес", "13 міс.", "не персональні, якщо відокремлені від адреси"),
    ("Telemetry", "Діагностика", "тампер, зворотний потік, порожня труба, помилки сенсора", "лічильники", "подія", 2, 4,
     "гарантійна аналітика для виробників", "законний інтерес", "5 р.", "прив'язка до адреси лише для ремонту"),
    ("Telemetry", "Акустика і тиск мережі", "шумові спектри логерів, тиск і витрата DMA", "акустичні датчики, DMA", "щоночі / 15 хв", 1, 5,
     "дані для навчання моделей, звіти", "дані водоканалу (договір)", "36 міс. сирі, далі ознаки", "не персональні; власність водоканалу - використання за договором"),
    ("Telemetry", "Якість зв'язку NB-IoT", "покриття в підвалах, затримки, втрати пакетів", "лічильники, мережа оператора", "щодоби", 1, 3,
     "карти покриття для операторів зв'язку", "законний інтерес", "13 міс.", "агрегати за будівлями"),
    ("Insights", "Прогноз ризику протікань", "бал ризику будинку 0-100", "ML-модель", "щомісяця", 3, 5,
     "AquaRisk Score API для страховиків", "згода власника / ОСББ на передачу балу", "строк договору зі страховиком + 5 р. журнали", "профілювання (ст. 22 GDPR): без автоматичних рішень із суттєвими наслідками без людини; пояснюваність"),
    ("Insights", "Виявлені витоки мережі", "координати витоку, оцінка втрат", "акустика + DMA + ML", "щодоби", 2, 5,
     "основний продукт (shared savings), не продається окремо", "договір з водоканалом", "строк договору", "критична інфраструктура: обмежений доступ"),
    ("Insights", "Прогноз попиту", "погодинний прогноз на 7 днів за DMA", "ML", "щодоби", 1, 4,
     "керування насосами (енергія), Insights-as-a-Service", "договір", "36 міс.", "-"),
    ("Insights", "Рекомендації мешканцям", "персональні поради з економії, порівняння з сусідами", "ML + правила", "щотижня", 3, 3,
     "утримання і перехід на платну підписку", "договір / згода на персоналізацію", "13 міс.", "прозорість логіки, opt-out з персоналізації"),
]
inv_hdr = ["Категорія", "Тип даних", "Приклади", "Джерело", "Частота", "Чутливість 1-5", "Цінність 1-5", "Використання / монетизація",
           "Правова підстава", "Зберігання", "Вимоги GDPR / CCPA"]
with open(RES / "data_inventory.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f, delimiter=";")
    w.writerow(inv_hdr)
    w.writerows(INV)
(RES / "data_inventory.md").write_text("# Data inventory\n\n" + table(inv_hdr, INV, right=False) + "\n", encoding="utf-8")

# ================================================================================================= 2. Data monetization, 24 міс.
# Вікно: січень 2028 - грудень 2029 (місяці 13-36 компанії). У 2028 даних пілотного міста вже достатньо для агрегатів.
DM_Y0, NM = 2028, 24
months = [(DM_Y0 + i // 12, i % 12) for i in range(NM)]
labels = [mlabel(y, m) for y, m in months]


def ramp(start, end_value, m0, m1, i):
    """Лінійне зростання від start у місяці m0 до end_value у m1 (індекси 0-23), до m0 - 0."""
    if i < m0:
        return 0.0
    return start + (end_value - start) * min(1.0, (i - m0) / max(1, m1 - m0))


DM = {k: [0.0] * NM for k in ("A_ins_fee", "A_ins_calls", "A_pm", "B_util", "B_report", "B_custom", "C_license", "C_dev", "C_research")}
VOL = {k: [0.0] * NM for k in ("insurers", "scores", "pm", "utilities", "api_calls")}
for i in range(NM):
    infl = 1.08 ** (i // 12)
    # A. AquaRisk Score API: страховики (платформа + плата за оцінку будинку), керуючі компанії (підписка)
    ins = round(ramp(1, 4, 3, 21, i))                    # 1 страховик з квітня 2028 (пілот), 4 до кінця 2029
    scores = ramp(2000, 30000, 3, 23, i)                 # оцінок будинків на місяць (полісники зі згодою)
    pm = round(ramp(2, 25, 6, 23, i))                    # керуючі компанії / ОСББ-платформи
    VOL["insurers"][i], VOL["scores"][i], VOL["pm"][i] = ins, scores, pm
    DM["A_ins_fee"][i] = ins * 40000 * infl / M * (0.5 if i < 6 else 1.0)     # перші 3 міс. пілоту - 50 % знижка
    DM["A_ins_calls"][i] = scores * 6.0 * infl / M
    DM["A_pm"][i] = pm * 2500 * infl / M
    # B. Network Intelligence: бенчмаркінг для водоканалів-неклієнтів, щорічний звіт, замовні дослідження для МФО / консультантів
    ut = round(ramp(1, 10, 5, 23, i))
    VOL["utilities"][i] = ut
    DM["B_util"][i] = ut * 30000 * infl / M
    DM["B_report"][i] = (12 * 120000 / M) * infl if (i % 12) == 11 else 0.0     # 12 примірників звіту в грудні
    DM["B_custom"][i] = 0.6 * infl if i in (8, 14, 20) else 0.0                 # 3 замовні дослідження
    # C. Urban Demand Insights: ліцензії на дані районів, звіти для девелоперів, дослідницькі партнерства
    DM["C_license"][i] = (4 * 150000 / M) * infl if (i % 12) == 2 and i >= 12 else (2 * 150000 / M if i == 8 else 0.0)
    DM["C_dev"][i] = round(ramp(1, 6, 4, 23, i)) * 45000 * infl / M
    DM["C_research"][i] = (1.2 / 12) if i >= 12 else 0.0                       # грант на спільний проєкт з університетом (50 % співфінансування)
    VOL["api_calls"][i] = scores + pm * 3000 + ut * 2000

MODELS = {"A. AquaRisk Score API (страховики, керуючі компанії)": ["A_ins_fee", "A_ins_calls", "A_pm"],
          "B. Network Intelligence (бенчмаркінг для водоканалів, МФО)": ["B_util", "B_report", "B_custom"],
          "C. Urban Demand Insights (місто, девелопери, дослідження)": ["C_license", "C_dev", "C_research"]}
rev_model = {k: [sum(DM[x][i] for x in v) for i in range(NM)] for k, v in MODELS.items()}
data_rev = [sum(v[i] for v in rev_model.values()) for i in range(NM)]

# витрати на інфраструктуру даних (собівартість) і команду (операційні)
storage_gb = [800 + 260 * i for i in range(NM)]          # озеро даних: сирі ряди + ознаки + агрегати, ГБ
infra = {
    "Сховище (озеро даних, резервні копії)": [g * 2.0 / M for g in storage_gb],
    "Обчислення: агрегація, ML, анонімізація": [(45000 + 1500 * i) / M for i in range(NM)],
    "API-шлюз і виклики": [(8000 + VOL["api_calls"][i] * 0.03) / M for i in range(NM)],
    "Інструменти приватності, моніторинг, безпека": [20000 / M] * NM,
    "Частка партнерам (реселери, ОСББ-платформи 15 %)": [DM["A_pm"][i] * 0.15 for i in range(NM)],
}
cogs = [sum(v[i] for v in infra.values()) for i in range(NM)]
team_fte = [2 if i < 3 else 3 if i < 9 else 4 if i < 15 else 5 for i in range(NM)]     # data PM, data engineer, data scientist, DPO 0.5 + sales
team = [team_fte[i] * 110000 * (1.1 ** (i // 12)) / M for i in range(NM)]
one_off = [0.0] * NM
one_off[0] = 0.35                                              # DPIA, юридичний аудит, політики, тест на повторну ідентифікацію
one_off[12] = 0.15                                             # повторний аудит, сертифікація (ISO 27701 - підготовка)
gross = [data_rev[i] - cogs[i] for i in range(NM)]
contrib = [gross[i] - team[i] - one_off[i] for i in range(NM)]

# доля в загальному доході: щомісячний дохід ядра - річний з частини 1, розподілений лінійним зростанням усередині року
def monthly_from_annual(year, total):
    prev_rate = None
    weights = [1 + 0.06 * m for m in range(12)]               # дохід росте впродовж року (розгортання)
    s = sum(weights)
    return [total * w / s for w in weights]


core_rev = []
for y in (2028, 2029):
    core_rev += monthly_from_annual(y, p1("Дохід", y) - p1("Data: знеособлена аналітика", y))
share_total = [data_rev[i] / (core_rev[i] + data_rev[i]) for i in range(NM)]
inv_total = sum(team) + sum(one_off)
roi_data = (sum(gross) - inv_total) / inv_total
core_ebitda = sum(p1("EBITDA", y) for y in (2028, 2029))
core_capex = sum(p1("Capex", y) for y in (2028, 2029))
roi_core = (core_ebitda - core_capex) / core_capex
OUT["data"] = {"revenue_24m": sum(data_rev), "y2028": sum(data_rev[:12]), "y2029": sum(data_rev[12:]), "cogs": sum(cogs), "gross": sum(gross),
               "gross_margin": sum(gross) / sum(data_rev), "team": sum(team), "one_off": sum(one_off), "contribution": sum(contrib),
               "share_total_24m": sum(data_rev) / (sum(core_rev) + sum(data_rev)), "share_last_month": share_total[-1],
               "roi_data": roi_data, "roi_core": roi_core, "core_rev_24m": sum(core_rev),
               "p1_data_2028_2029": p1("Data: знеособлена аналітика", 2028) + p1("Data: знеособлена аналітика", 2029),
               "by_model": {k: sum(v) for k, v in rev_model.items()}, "breakeven_month": next((labels[i] for i in range(NM) if sum(contrib[:i + 1]) >= 0), None),
               "monthly_contrib_positive_from": next((labels[i] for i in range(NM) if contrib[i] > 0 and all(c > 0 for c in contrib[i:])), None),
               "storage_tb_end": storage_gb[-1] / 1000, "api_calls_end": VOL["api_calls"][-1]}

rows_dm = [[k] + [fmt(v * 1000, 0) for v in vals] + [f"**{fmt(sum(vals) * 1000, 0)}**"] for k, vals in rev_model.items()]
rows_dm.append(["**Дохід від даних**"] + [fmt(v * 1000, 0) for v in data_rev] + [f"**{fmt(sum(data_rev) * 1000, 0)}**"])
rows_dm += [["  " + k] + [fmt(v * 1000, 0) for v in vals] + [fmt(sum(vals) * 1000, 0)] for k, vals in infra.items()]
rows_dm += [["Собівартість (інфраструктура даних)"] + [fmt(v * 1000, 0) for v in cogs] + [fmt(sum(cogs) * 1000, 0)],
            ["**Валовий прибуток**"] + [fmt(v * 1000, 0) for v in gross] + [f"**{fmt(sum(gross) * 1000, 0)}**"],
            ["Валова маржа"] + [f"{g / r * 100:.0f} %" if r else "-" for g, r in zip(gross, data_rev)] + [f"{sum(gross) / sum(data_rev) * 100:.0f} %"],
            ["Команда даних (FTE)"] + [str(x) for x in team_fte] + [""],
            ["Команда даних"] + [fmt(v * 1000, 0) for v in team] + [fmt(sum(team) * 1000, 0)],
            ["Разові: DPIA, аудит, політики"] + [fmt(v * 1000, 0) for v in one_off] + [fmt(sum(one_off) * 1000, 0)],
            ["**Внесок у прибуток**"] + [fmt(v * 1000, 0) for v in contrib] + [f"**{fmt(sum(contrib) * 1000, 0)}**"],
            ["Частка в загальному доході"] + [f"{s * 100:.1f} %" for s in share_total] + [f"{OUT['data']['share_total_24m'] * 100:.1f} %"]]
dm_md = table(["тис. грн"] + labels + ["24 міс."], rows_dm)
vol_md = table(["Обсяги"] + labels, [["Страховиків-клієнтів"] + [str(v) for v in VOL["insurers"]], ["Оцінок будинків / міс."] + [fmt(v, 0) for v in VOL["scores"]],
                                    ["Керуючих компаній"] + [str(v) for v in VOL["pm"]], ["Водоканалів (бенчмаркінг)"] + [str(v) for v in VOL["utilities"]],
                                    ["API-викликів / міс."] + [fmt(v, 0) for v in VOL["api_calls"]], ["Озеро даних, ТБ"] + [f"{g / 1000:.1f}" for g in storage_gb]])
(RES / "data_monetization_24m.md").write_text("# Data monetization: прогноз на 24 місяці (січень 2028 - грудень 2029)\n\n" + dm_md + "\n\n## Обсяги\n\n" + vol_md + "\n",
                                              encoding="utf-8")
with open(RES / "data_monetization_24m.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f, delimiter=";")
    w.writerow(["показник, тис. грн"] + labels)
    for r in rows_dm:
        w.writerow([r[0].replace("*", "").strip()] + [c.replace("*", "") for c in r[1:-1]])

fig, ax = plt.subplots(figsize=(11, 4.6))
bottom = [0.0] * NM
for (k, v), c in zip(rev_model.items(), ["#1f5fa8", "#2e9e6b", "#e39b2d"]):
    ax.bar(range(NM), [x * 1000 for x in v], bottom=bottom, color=c, label=k.split(" (")[0])
    bottom = [b + x * 1000 for b, x in zip(bottom, v)]
ax.plot(range(NM), [c * 1000 for c in cogs], "k--", lw=1, label="Собівартість інфраструктури")
ax.plot(range(NM), [(c + t) * 1000 for c, t in zip(cogs, team)], "r:", lw=1.5, label="Собівартість + команда")
ax.set_xticks(range(NM))
ax.set_xticklabels(labels, rotation=60, fontsize=8)
ax.set_ylabel("тис. грн / міс.")
ax.set_title(f"Дохід від даних за 24 міс.: {fmt(sum(data_rev), 1)} млн грн, валова маржа {OUT['data']['gross_margin'] * 100:.0f} %")
ax.legend(fontsize=8, loc="upper left")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(RES / "data_revenue.png", dpi=120)

# ================================================================================================= 3. AARRR
# B2B2C (мешканці): платна підписка 35 грн/міс, пілотне місто 2028. Валовий прибуток на підписника на місяць:
sub_price = 35.0
gm_sub = sub_price * (1 - 0.12 - 0.05) - 6.0 - 1.2 - 1.5           # збір платежів, борги, NB-IoT, хмара, підтримка
churn_m = 0.012
life_m = min(1 / churn_m, 120)
ltv_sub = gm_sub * life_m * (1 - 0.18)                               # після податку
CH_RES = [  # канал, бюджет грн/міс на етапі 4 міст (2031, ~2 000 нових підписників/міс.), CAC грн, конверсія, KPI
    ("Вкладка в рахунок водоканалу + QR", 33000, 45, "1.5 % отримувачів рахунку реєструються, 20 % з них купують", "реєстрації з QR, CAC, конверсія в оплату"),
    ("ОСББ: збори будинку, пілот «розумний будинок»", 50000, 160, "12 % квартир будинку після зборів", "будинків з >= 30 % підписників"),
    ("Страховики: знижка на поліс за захист від протікань", 28000, 110, "8 % полісників у зоні покриття", "підписники з промокодом страховика"),
    ("Реферальна програма (місяць безкоштовно обом)", 22000, 70, "0.25 запрошення на підписника, 35 % приймають", "k-фактор, частка нових з рефералів"),
    ("Монтажники при заміні / повірці лічильника", 38000, 220, "30 % тих, кому міняють лічильник", "продажі на точці заміни"),
    ("Соцмережі: таргет за районами, історії протікань", 33000, 260, "1.1 % CTR, 6 % реєстрацій з переходу", "CPC, CPA, ROAS"),
    ("Контент і місцеві медіа: «скільки коштує протікання»", 16000, 150, "органіка, PR", "охоплення, згадки, переходи"),
]
CH_UT = [  # канал, бюджет грн/міс, CAC на контракт, конверсія, KPI
    ("Кейс пілотного міста + whitepaper (NRW 42 % -> 26 %)", 45000, 0.9, "лід -> зустріч 25 %", "завантаження, ліди"),
    ("Галузеві події: асоціація водоканалів, форуми міст", 80000, 1.4, "зустріч -> пропозиція 30 %", "зустрічі з директорами водоканалів"),
    ("МФО-програми (ЄБРР, ЄІБ, NEFCO, Світовий банк)", 60000, 1.1, "проєкт МФО -> тендер 40 %", "водоканали в програмах МФО"),
    ("Виробники лічильників (спільні пропозиції)", 30000, 0.8, "спільна пропозиція -> пілот 20 %", "спільні тендери"),
    ("Моніторинг тендерів Prozorro + пряма робота", 50000, 1.6, "тендер -> перемога 35 %", "тендери, частка перемог"),
]
blend_cac_res = sum(b for _, b, _, _, _ in CH_RES) / sum(b / c for _, b, c, _, _ in CH_RES)
new_subs_m = sum(b / c for _, b, c, _, _ in CH_RES)
city_contract_value = p1("Shared savings (частка економії)", 2029)          # орієнтир: річна частка однієї території
OUT["aarrr"] = {"gm_sub": gm_sub, "ltv_sub": ltv_sub, "cac_res": blend_cac_res, "ltv_cac_res": ltv_sub / blend_cac_res,
                "new_subs_month": new_subs_m, "budget_res": sum(b for _, b, _, _, _ in CH_RES), "budget_ut": sum(b for _, b, _, _, _ in CH_UT),
                "cac_payback_m": blend_cac_res / gm_sub}
res_md = table(["Канал (мешканці, B2B2C)", "Бюджет, грн/міс.", "CAC, грн", "Нових підписників / міс.", "Припущення конверсії", "KPI"],
               [[c, fmt(b, 0), fmt(cac, 0), fmt(b / cac, 0), conv, k] for c, b, cac, conv, k in CH_RES] +
               [["**Разом / змішаний**", fmt(OUT["aarrr"]["budget_res"], 0), fmt(blend_cac_res, 0), fmt(new_subs_m, 0), "", ""]], right=False)
ut_md = table(["Канал (водоканали, B2G)", "Бюджет, грн/міс.", "CAC на контракт, млн грн", "Конверсія", "KPI"],
              [[c, fmt(b, 0), fmt(cac, 1), conv, k] for c, b, cac, conv, k in CH_UT], right=False)
cohort = {"D1": 0.72, "D7": 0.58, "D30": 0.47, "D90": 0.40, "M6": 0.36, "M12": 0.33}
(RES / "aarrr.md").write_text("# AARRR\n\n## Acquisition: мешканці\n\n" + res_md + "\n\n## Acquisition: водоканали\n\n" + ut_md +
                              f"\n\nВаловий прибуток на підписника: {gm_sub:.1f} грн/міс.; LTV (після податку, відтік {churn_m * 100:.1f} %/міс.): {fmt(ltv_sub, 0)} грн; "
                              f"змішаний CAC {blend_cac_res:.0f} грн; LTV:CAC = {ltv_sub / blend_cac_res:.1f}; окупність CAC {blend_cac_res / gm_sub:.1f} міс.\n", encoding="utf-8")

# ================================================================================================= 4. Масштабування: хмара, команда, підтримка (2027-2028)
OPS_Y0 = 2027
ops_months = [(OPS_Y0 + i // 12, i % 12) for i in range(24)]
ops_labels = [mlabel(y, m) for y, m in ops_months]
dep_end = {2026: 0, 2027: 1000 + 1500 + 3000 + 2000 + 300, 2028: 3000 + 3500 + 12000 + 8000 + 900}   # пілотне місто, кінець року (частина 1)
endpoints = []
for i in range(24):
    y, m = ops_months[i]
    endpoints.append(dep_end[y - 1] + (dep_end[y] - dep_end[y - 1]) * (m + 1) / 12)
app_users = [e * 0.55 + 400 * min(i, 6) for i, e in enumerate(endpoints)]           # мешканці з застосунком (будинки, квартири) + юрособи
msgs_m = [e * 4 * 30 for e in endpoints]                                              # 4 повідомлення на добу (кожне з 6 погодинними показами)
storage_ts = [sum(e * 24 * 30 * 40 for e in endpoints[:i + 1]) / 1e9 for i in range(24)]   # ГБ часових рядів, 40 байт на показ
CLOUD = {
    "Прийом повідомлень (IoT-шлюз, черга)": [m / M * 45 / 1000 + 4000 / 1000 for m in msgs_m],           # тис. грн
    "БД часових рядів (кластер + зберігання)": [(18000 + s * 3.0) / 1000 for s in storage_ts],
    "Застосунки і API (контейнери)": [(14000 * math.ceil(max(e, 1) / 50000) + 6 * u / 100) / 1000 for e, u in zip(endpoints, app_users)],
    "CDN, push, email, SMS": [(2500 + 0.35 * u) / 1000 for u in app_users],
    "Резервні копії, моніторинг, безпека": [9000 / 1000] * 24,
}
cloud_total = [sum(v[i] for v in CLOUD.values()) for i in range(24)]
cloud_md = table(["тис. грн / міс."] + ops_labels[::3] + ["Разом 24 міс."],
                 [[k] + [fmt(v[i], 1) for i in range(0, 24, 3)] + [fmt(sum(v), 0)] for k, v in CLOUD.items()] +
                 [["**Разом**"] + [fmt(cloud_total[i], 1) for i in range(0, 24, 3)] + [f"**{fmt(sum(cloud_total), 0)}**"],
                  ["Пристроїв у роботі"] + [fmt(endpoints[i], 0) for i in range(0, 24, 3)] + [""],
                  ["Користувачів застосунку"] + [fmt(app_users[i], 0) for i in range(0, 24, 3)] + [""],
                  ["Повідомлень / міс., млн"] + [f"{msgs_m[i] / M:.2f}" for i in range(0, 24, 3)] + [""],
                  ["Часові ряди, ГБ"] + [f"{storage_ts[i]:.0f}" for i in range(0, 24, 3)] + [""]])
OUT["cloud"] = {"total_24m_mln": sum(cloud_total) / 1000, "p1_cloud_2027_2028": p1("Хмара і ПЗ", 2027) + p1("Хмара і ПЗ", 2028),
                "endpoints_end": endpoints[-1], "per_endpoint_end": cloud_total[-1] * 1000 / endpoints[-1]}

# команда: місяць найму кожної ролі (індекс 0-23)
HIRES = [
    ("Керівництво", "CEO (засновник)", 0), ("Керівництво", "CTO (засновник)", 0), ("Керівництво", "CFO / фінансування проєктів", 3),
    ("Продукт і розробка", "Backend / IoT-платформа", 0), ("Продукт і розробка", "Backend / IoT-платформа", 0), ("Продукт і розробка", "Frontend / мобільний", 1),
    ("Продукт і розробка", "Product manager", 2), ("Продукт і розробка", "DevOps / SRE", 2), ("Продукт і розробка", "QA", 5),
    ("Продукт і розробка", "Мобільний розробник", 8), ("Продукт і розробка", "Backend", 14),
    ("Дані і ML", "Data engineer", 1), ("Дані і ML", "Data scientist (витоки, NRW)", 3), ("Дані і ML", "Data product manager", 12), ("Дані і ML", "Data scientist (ризик)", 15),
    ("Впровадження", "Керівник впровадження", 0), ("Впровадження", "Інженер DMA / акустики", 1), ("Впровадження", "Інженер DMA / акустики", 4),
    ("Впровадження", "Інтегратор білінгу / ГІС", 2), ("Впровадження", "Координатор монтажу", 3), ("Впровадження", "Координатор монтажу", 10),
    ("Продажі і партнерства", "Директор з продажів (B2G)", 6), ("Продажі і партнерства", "Менеджер B2B / партнерств", 9), ("Продажі і партнерства", "Маркетинг B2B2C", 10),
    ("Підтримка і безпека", "Customer success (водоканал)", 4), ("Підтримка і безпека", "Підтримка мешканців L1", 9), ("Підтримка і безпека", "Підтримка мешканців L1", 16),
    ("Підтримка і безпека", "Інженер безпеки / DPO (0.5)", 6),
]
SAL = {"Керівництво": 140000, "Продукт і розробка": 120000, "Дані і ML": 125000, "Впровадження": 85000, "Продажі і партнерства": 95000, "Підтримка і безпека": 60000}
depts = list(SAL)
head = {d: [sum(1 for dd, _, m in HIRES if dd == d and m <= i) for i in range(24)] for d in depts}
head_total = [sum(head[d][i] for d in depts) for i in range(24)]
budget = {d: sum(head[d][i] * SAL[d] * (1.1 if i >= 12 else 1.0) for i in range(24)) / M for d in depts}
hire_md = table(["Відділ"] + ops_labels + ["Бюджет 24 міс., млн грн"],
                [[d] + [str(x) for x in head[d]] + [fmt(budget[d])] for d in depts] +
                [["**Разом**"] + [f"**{x}**" for x in head_total] + [f"**{fmt(sum(budget.values()))}**"]])
OUT["team"] = {"m1": head_total[0], "m12": head_total[11], "m24": head_total[23], "budget_24m": sum(budget.values()),
               "p1_staff_2027_2028": p1("Персонал", 2027) + p1("Персонал", 2028)}

# підтримка: звернення на 1 000 користувачів знижуються завдяки самообслуговуванню і чат-боту
tickets_per_k = [60 - 35 * min(1, i / 20) for i in range(24)]
deflect = [0.35 * min(1, max(0, i - 4) / 14) for i in range(24)]
tickets = [u / 1000 * t for u, t in zip(app_users, tickets_per_k)]
human = [t * (1 - d) for t, d in zip(tickets, deflect)]
agents = [max(1, math.ceil(h / 550)) for h in human]
sup_md = table(["Підтримка"] + ops_labels[::3],
               [["Користувачів застосунку"] + [fmt(app_users[i], 0) for i in range(0, 24, 3)],
                ["Звернень на 1 000 користувачів"] + [f"{tickets_per_k[i]:.0f}" for i in range(0, 24, 3)],
                ["Звернень / міс."] + [fmt(tickets[i], 0) for i in range(0, 24, 3)],
                ["Вирішено чат-ботом і базою знань"] + [f"{deflect[i] * 100:.0f} %" for i in range(0, 24, 3)],
                ["До операторів / міс."] + [fmt(human[i], 0) for i in range(0, 24, 3)],
                ["Операторів L1 (550 звернень на особу)"] + [str(agents[i]) for i in range(0, 24, 3)]])
(RES / "scaling.md").write_text("# Scaling: хмара, команда, підтримка (2027-2028)\n\n## Хмара\n\n" + cloud_md + "\n\n## Найм\n\n" + hire_md +
                                "\n\n## Підтримка\n\n" + sup_md + "\n", encoding="utf-8")
OUT["support"] = {"tickets_end": tickets[-1], "agents_end": agents[-1], "users_end": app_users[-1]}

# ================================================================================================= 5. Фінансування: помісячний cash flow 2027-2029
FUND_YEARS = [2027, 2028, 2029, 2030]
cf_months, cf_labels = [], []
for y in FUND_YEARS:
    w_rev = [1 + 0.06 * m for m in range(12)]
    s = sum(w_rev)
    hw = p1("Capex", y)
    for m in range(12):
        rev = p1("Дохід грошовий", y) * w_rev[m] / s
        opex = (p1("Операційні витрати", y) + p1("Податок", y)) / 12
        capex = hw / 12
        cf_months.append({"y": y, "rev": rev, "opex": opex, "capex": capex, "fcf": rev - opex - capex})
        cf_labels.append(mlabel(y, m))
platform_share = {2027: 22.0, 2028: 8.0, 2029: 8.7, 2030: 9.0}       # частина capex - платформа (фінансується капіталом)
DEBT_SHARE, RATE = 0.70, 0.14
ROUNDS = {"Pre-seed": (2026, 9, 0.30), "Seed": (2027, 0, 2.0), "Bridge (SAFE)": (2028, 5, 1.0), "Series A": (2029, 2, 4.5)}   # рік, місяць, $ млн
equity_in = [0.0] * len(cf_months)
for name, (y, m, usd) in ROUNDS.items():
    if y >= 2027:
        equity_in[(y - 2027) * 12 + m] += usd * FX[y]
cash = ROUNDS["Pre-seed"][2] * FX[2026] - 2.0              # до 2027: прототип, юридичне оформлення, тендер (2 млн грн)
debt, rows_f, min_cash = 0.0, [], (None, 1e9)
for i, c in enumerate(cf_months):
    hw_capex = c["capex"] - platform_share[c["y"]] / 12
    draw = DEBT_SHARE * max(0.0, hw_capex)                 # проєктний кредит SPV на 70 % обладнання
    interest = debt * RATE / 12
    debt += draw
    cash += c["fcf"] + draw - interest + equity_in[i]
    burn = -(c["fcf"] + draw - interest)
    rows_f.append({"m": cf_labels[i], "fcf": c["fcf"], "draw": draw, "interest": interest, "equity": equity_in[i], "cash": cash, "debt": debt, "burn": burn})
    if cash < min_cash[1]:
        min_cash = (cf_labels[i], cash)
for i, r in enumerate(rows_f):
    fut = [max(0.0, x["burn"]) for x in rows_f[i + 1:i + 7]]
    avg = sum(fut) / len(fut) if fut else 0
    r["runway"] = (r["cash"] / avg) if avg > 0.01 else None
fund_md = table(["Місяць", "FCF (ч. 1)", "Кредит SPV", "Відсотки 14 %", "Капітал", "Залишок коштів", "Борг", "Runway, міс."],
                [[r["m"], fmt(r["fcf"]), fmt(r["draw"]), fmt(r["interest"]), fmt(r["equity"]) if r["equity"] else "", fmt(r["cash"]), fmt(r["debt"]),
                  ("> 24" if r["runway"] is None or r["runway"] > 24 else f"{r['runway']:.0f}")] for r in rows_f])
(RES / "funding_monthly.md").write_text("# Помісячний cash flow і фінансування, 2027-2030 (млн грн)\n\n" + fund_md + "\n", encoding="utf-8")
OUT["funding"] = {"min_cash": min_cash, "debt_end_2030": rows_f[-1]["debt"], "cash_end_2030": rows_f[-1]["cash"],
                  "equity_total_usd": sum(v[2] for v in ROUNDS.values()), "debt_end_2028": rows_f[23]["debt"],
                  "cash_before_A": rows_f[25]["cash"], "runway_after_seed": rows_f[0]["runway"], "runway_after_A": rows_f[26]["runway"],
                  "interest_total": sum(r["interest"] for r in rows_f)}

fig, ax = plt.subplots(figsize=(11, 4.6))
ax.plot(range(len(rows_f)), [r["cash"] for r in rows_f], "-", color="#1f5fa8", lw=2, label="Залишок коштів")
ax.plot(range(len(rows_f)), [r["debt"] for r in rows_f], "--", color="#b04a4a", lw=1.5, label="Проєктний борг SPV")
for name, (y, m, usd) in ROUNDS.items():
    if y >= 2027:
        i = (y - 2027) * 12 + m
        ax.annotate(f"{name} ${usd} млн", (i, rows_f[i]["cash"]), xytext=(i + 1, rows_f[i]["cash"] + 40), arrowprops={"arrowstyle": "->"}, fontsize=9)
ax.axhline(0, color="#333", lw=0.8)
ax.set_xticks(range(0, len(rows_f), 3))
ax.set_xticklabels(cf_labels[::3], rotation=45, fontsize=8)
ax.set_ylabel("млн грн")
ax.set_title("Фінансування 2027-2030: капітал (раунди) + проєктний кредит на 70 % обладнання")
ax.legend(fontsize=8)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(RES / "funding.png", dpi=120)

# ================================================================================================= 6. Оцінка вартості
fcf = {y: p1("FCF", y) for y in YEARS}
rev = {y: p1("Дохід", y) for y in YEARS}
ebitda = {y: p1("EBITDA", y) for y in YEARS}


def dcf(at, r, tv_growth=0.03, renew=0.5):
    """DCF на початок року at: FCF at..2040 + термінальна вартість на кінець 2036 (поновлення частини контрактів і нові міста)."""
    pv = sum(fcf[y] / (1 + r) ** (y - at + 1) for y in YEARS if y >= at)
    tv = fcf[2036] * renew * (1 + tv_growth) / (r - tv_growth)
    pv_tv = tv / (1 + r) ** (2036 - at + 1)
    return pv, pv_tv


val = {}
for name, r, renew in (("низький", 0.22, 0.3), ("середній", 0.18, 0.5), ("високий", 0.16, 0.7)):
    pv, tv = dcf(2033, r, renew=renew)
    val[name] = {"dcf": pv + tv, "pv": pv, "tv": tv}
mult = {"низький": 2.0, "середній": 3.0, "високий": 4.5}
ev_ebitda = {"низький": 6.0, "середній": 9.0, "високий": 12.0}
for k in val:
    val[k]["rev_mult"] = rev[2033] * mult[k]
    val[k]["ebitda_mult"] = ebitda[2033] * ev_ebitda[k]
    val[k]["avg"] = (val[k]["dcf"] + val[k]["rev_mult"] + val[k]["ebitda_mult"]) / 3
    val[k]["usd"] = val[k]["avg"] / FX[2033]
# оцінка на момент Series A (березень 2029): DCF за ставкою венчурного ризику
pv_a, tv_a = dcf(2029, 0.35, renew=0.5)
run_rate_2028 = rev[2029] / 12 * 12 * 0.7                   # річний темп доходу на початку 2029 (оцінка)
seriesA = {"dcf_35": (pv_a + tv_a) / FX[2029], "rev_mult": rev[2028] * 6 / FX[2029]}
seriesA["pre_money_usd"] = round((seriesA["dcf_35"] + seriesA["rev_mult"]) / 2, 1)
seriesA["post_money_usd"] = seriesA["pre_money_usd"] + ROUNDS["Series A"][2]
seriesA["dilution"] = ROUNDS["Series A"][2] / seriesA["post_money_usd"]
COMPS = [  # компанія, сегмент, EV/Revenue (орієнтовно), EV/EBITDA (орієнтовно), примітка
    ("Itron", "AMI, лічильники, аналітика (США)", "1.5-2.5x", "15-20x", "найближчий за продуктом, апаратна частка велика"),
    ("Badger Meter", "лічильники води, BlueEdge, NB-IoT / LTE-M (США)", "5-8x", "25-35x", "преміум за зростання SaaS-частки"),
    ("Xylem (Sensus)", "водні технології, AMI, аналітика (США)", "3-4.5x", "18-25x", "стратегічний покупець"),
    ("Landis+Gyr", "AMI, лічильники (Швейцарія)", "0.8-1.5x", "8-12x", "переважно електроенергія"),
    ("Kamstrup", "ультразвукові лічильники, акустика (Данія, приватна)", "н/д", "н/д", "лідер Європи, приватна компанія"),
    ("Diehl Metering", "лічильники, AMI (Німеччина, приватна)", "н/д", "н/д", "активна в Східній Європі"),
    ("Arad Group", "лічильники води, AMI (Ізраїль, приватна)", "н/д", "н/д", "акустика, NRW-сервіси"),
]
OUT["valuation"] = {"exit_2033": {k: {kk: round(vv, 1) for kk, vv in v.items()} for k, v in val.items()}, "series_a": seriesA,
                    "rev_2033": rev[2033], "ebitda_2033": ebitda[2033], "fx_2033": FX[2033]}
val_md = table(["Метод (на 2033 рік), млн грн", "Низький", "Середній", "Високий"],
               [["DCF (FCF 2033-2040 + поновлення контрактів)"] + [fmt(val[k]["dcf"], 0) for k in val],
                ["  ставка / частка поновлень", "22 % / 30 %", "18 % / 50 %", "16 % / 70 %"],
                ["Revenue multiple (дохід 2033 = " + fmt(rev[2033], 0) + ")"] + [fmt(val[k]["rev_mult"], 0) for k in val],
                ["  мультиплікатор", "2.0x", "3.0x", "4.5x"],
                ["EV/EBITDA (EBITDA 2033 = " + fmt(ebitda[2033], 0) + ")"] + [fmt(val[k]["ebitda_mult"], 0) for k in val],
                ["  мультиплікатор", "6x", "9x", "12x"],
                ["**Середнє, млн грн**"] + [f"**{fmt(val[k]['avg'], 0)}**" for k in val],
                ["**Середнє, $ млн (курс " + str(FX[2033]) + ")**"] + [f"**{val[k]['usd']:.0f}**" for k in val]])
comps_md = table(["Компанія", "Сегмент", "EV/Revenue", "EV/EBITDA", "Примітка"], COMPS, right=False)
(RES / "valuation.md").write_text("# Оцінка вартості\n\n" + val_md + "\n\n## Порівняльні компанії (орієнтовні мультиплікатори)\n\n" + comps_md + "\n", encoding="utf-8")

# ================================================================================================= 7. North Star
# Перевірена економія води (реальні + видимі втрати), тис. м3/міс., усі міста; річні значення - частина 1,
# віднесені на середину року, між ними - лінійна інтерполяція
import re  # noqa: E402
ss = (ROOT.parent / "IoTPR10" / "results" / "shared_savings.md").read_text(encoding="utf-8")
def md_row(prefix):
    line = next(l for l in ss.splitlines() if l.startswith("| " + prefix))
    return [float(x.replace(" ", "")) for x in line.split("|")[2:12]]
saved = [a + b for a, b in zip(md_row("Реальні втрати: зменшення"), md_row("Видимі втрати: повернуто"))]   # млн м3/рік, 2027-2036
mid = {2027 + i: v * 1000 / 12 for i, v in enumerate(saved)}
def at(t):                      # t - рік з дробовою частиною
    y0 = int(math.floor(t - 0.5))
    a, b = mid.get(y0, 0), mid.get(y0 + 1, mid[2027] * 2 if y0 < 2027 else 0)
    if y0 < 2027:
        return mid[2027] * max(0, t - 2027) / 0.5 if t < 2027.5 else mid[2027]
    return a + (b - a) * (t - (y0 + 0.5))
nsm_q = [(f"Q{q + 1} {y}", at(y + (q * 3 + 2) / 12)) for y in (2027, 2028, 2029) for q in range(4)]
OUT["nsm"] = [(k, round(v)) for k, v in nsm_q]
OUT["nsm_year_avg"] = {y: round(mid[y]) for y in (2027, 2028, 2029, 2030)}

(RES / "part2.json").write_text(json.dumps(OUT, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
print(json.dumps(OUT, ensure_ascii=False, indent=1, default=str)[:6000])

# ------------------------------------------------------------------------------------------------ ряди для Excel-моделі
ARR = {"labels": labels, "vol": VOL, "team_fte": team_fte, "storage_gb": storage_gb, "core_rev": core_rev,
       "report_copies": [12 if (i % 12) == 11 else 0 for i in range(NM)], "custom": [1 if i in (8, 14, 20) else 0 for i in range(NM)],
       "licenses": [4 if ((i % 12) == 2 and i >= 12) else (2 if i == 8 else 0) for i in range(NM)],
       "dev_reports": [round(ramp(1, 6, 4, 23, i)) for i in range(NM)], "research": [1 if i >= 12 else 0 for i in range(NM)],
       "pilot_discount": [0.5 if i < 6 else 1.0 for i in range(NM)], "one_off": one_off,
       "fund_labels": cf_labels, "fund_fcf": [c["fcf"] for c in cf_months], "fund_hw": [c["capex"] - platform_share[c["y"]] / 12 for c in cf_months],
       "rounds": ROUNDS, "fx": FX, "hires": HIRES, "sal": SAL, "ops_labels": ops_labels, "ch_res": CH_RES, "ch_ut": CH_UT,
       "p1": {k: v for k, v in P.items()}, "years": YEARS, "inventory": INV, "inv_hdr": inv_hdr, "cohort": cohort, "comps": COMPS,
       "data_check": {"rev": sum(data_rev), "cogs": sum(cogs), "team": sum(team), "contrib": sum(contrib)},
       "fund_check": {"min_cash": min_cash, "cash_end": rows_f[-1]["cash"], "debt_end": rows_f[-1]["debt"]}}
(RES / "part2_arrays.json").write_text(json.dumps(ARR, ensure_ascii=False, default=str), encoding="utf-8")
