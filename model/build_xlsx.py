"""Збирає Excel-модель AquaSense_Financial_Model.xlsx з results/part2_arrays.json (формули, а не готові числа).

python model/build_xlsx.py      ->  AquaSense_Financial_Model.xlsx
Синій текст - вхідні дані, чорний - формули, зелений - посилання на інший аркуш; жовта заливка - ключові припущення.
"""
import json
from pathlib import Path

from openpyxl import Workbook
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as L

ROOT = Path(__file__).resolve().parents[1]
A = json.loads((ROOT / "results" / "part2_arrays.json").read_text(encoding="utf-8"))
OUT = ROOT / "AquaSense_Financial_Model.xlsx"

F = "Arial"
BLUE, BLACK, GREEN = Font(name=F, color="0000FF"), Font(name=F, color="000000"), Font(name=F, color="008000")
BOLD = Font(name=F, bold=True)
TITLE = Font(name=F, bold=True, size=14)
HDR_FILL = PatternFill("solid", fgColor="DCE6F1")
KEY_FILL = PatternFill("solid", fgColor="FFFF00")
TOTAL_FILL = PatternFill("solid", fgColor="F2F2F2")
THIN = Border(bottom=Side(style="thin", color="BFBFBF"))
NUM = '#,##0;(#,##0);"-"'
NUM1 = '#,##0.0;(#,##0.0);"-"'
NUM2 = '#,##0.00;(#,##0.00);"-"'
PCT = '0.0%;(0.0%);"-"'
MULT = '0.0"x"'
SRC_P1 = "Джерело: фінансова модель частини 1, IoTPR10/model/model.py -> results/cashflow.csv (базовий сценарій)"

wb = Workbook()


def put(ws, ref, value, font=None, fmt=None, fill=None, bold=False, comment=None, wrap=False):
    c = ws[ref]
    c.value = value
    c.font = font or (BOLD if bold else (BLACK if isinstance(value, str) and str(value).startswith("=") else Font(name=F)))
    if bold and font is None:
        c.font = BOLD
    if fmt:
        c.number_format = fmt
    if fill:
        c.fill = fill
    if comment:
        c.comment = Comment(comment, "AquaSense model")
    if wrap:
        c.alignment = Alignment(wrap_text=True, vertical="top")
    return c


def header(ws, row, values, start=1):
    for j, v in enumerate(values):
        c = ws.cell(row=row, column=start + j, value=v)
        c.font = BOLD
        c.fill = HDR_FILL
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


# =========================================================================================== Assumptions
ws = wb.active
ws.title = "Assumptions"
put(ws, "A1", "AquaSense: припущення моделі (частини 1 і 2)", TITLE)
put(ws, "A2", "Легенда: синій - вхідні дані (можна змінювати), чорний - формули, зелений - посилання на інший аркуш, жовта заливка - ключові припущення.")
header(ws, 4, ["Параметр", "Значення", "Одиниця / джерело"])
AS = {}
rows = [
    ("Загальні", None, None, None),
    ("fx2027", "Курс у 2027 р.", 42.0, "грн за $; прогноз", True),
    ("fx_g", "Знецінення гривні на рік", 0.04, "частка; прогноз", False),
    ("infl", "Інфляція цін і тарифів", 0.08, "частка на рік; як у частині 1", False),
    ("wage_g", "Зростання зарплат", 0.10, "частка на рік; як у частині 1", False),
    ("tax", "Податок на прибуток", 0.18, "ПКУ, ставка 18 %", False),
    ("Монетизація даних (ціни 2028 р.)", None, None, None),
    ("ins_fee", "AquaRisk: платформа для страховика", 40000, "грн/міс.; оцінка за цінністю (див. README)", True),
    ("score_price", "AquaRisk: оцінка одного будинку", 6.0, "грн за оцінку на місяць", True),
    ("pm_fee", "AquaRisk: підписка керуючої компанії", 2500, "грн/міс.", False),
    ("pm_calls", "API-викликів на керуючу компанію", 3000, "викликів/міс.", False),
    ("ut_fee", "Network Intelligence: підписка водоканалу", 30000, "грн/міс.", True),
    ("ut_calls", "API-викликів на водоканал", 2000, "викликів/міс.", False),
    ("report_price", "Річний звіт бенчмаркінгу, примірник", 120000, "грн", False),
    ("custom_price", "Замовне дослідження (МФО, консультанти)", 600000, "грн за проєкт", False),
    ("license_price", "Ліцензія на дані району (Urban Demand)", 150000, "грн на рік", False),
    ("dev_price", "Звіт для девелопера", 45000, "грн", False),
    ("research_annual", "Дослідницьке партнерство (грант, 50 % співфінансування)", 1200000, "грн на рік", False),
    ("Інфраструктура і команда даних", None, None, None),
    ("storage_price", "Зберігання", 2.0, "грн за ГБ на місяць (хмара + резервні копії)", False),
    ("compute_base", "Обчислення: база", 45000, "грн/міс.", False),
    ("compute_step", "Обчислення: приріст", 1500, "грн/міс. щомісяця", False),
    ("api_base", "API-шлюз: база", 8000, "грн/міс.", False),
    ("api_call", "API: вартість виклику", 0.03, "грн", False),
    ("privacy", "Інструменти приватності, моніторинг, безпека", 20000, "грн/міс.", False),
    ("partner_share", "Частка реселерам (з підписок керуючих компаній)", 0.15, "частка", False),
    ("fte_cost", "Вартість FTE команди даних", 110000, "грн/міс. з податками", False),
    ("Юніт-економіка підписки мешканця", None, None, None),
    ("sub_price", "Підписка мешканця", 35.0, "грн/міс.; частина 1", True),
    ("collect", "Комісія водоканалу за збір платежів", 0.12, "частка; частина 1", False),
    ("baddebt", "Безнадійні борги", 0.05, "частка; частина 1", False),
    ("nbiot", "NB-IoT", 6.0, "грн/пристрій/міс.; частина 1", False),
    ("cloud_ep", "Хмара на пристрій", 1.2, "грн/міс.; частина 1", False),
    ("support_ep", "Підтримка на квартиру", 1.5, "грн/міс.; частина 1", False),
    ("churn", "Відтік підписки", 0.012, "частка на місяць; ціль (бенчмарк споживчих IoT-підписок 1-2 %)", True),
    ("life_cap", "Максимальний строк життя (строк лічильника)", 120, "місяців", False),
    ("Фінансування і оцінка", None, None, None),
    ("init_cash_other", "Витрати до 2027 р. (прототип, юр. оформлення, тендер)", 2.0, "млн грн", False),
    ("debt_share", "Частка обладнання в кредит SPV", 0.70, "частка; проєктне фінансування", True),
    ("rate", "Ставка проєктного кредиту", 0.14, "річних, гривня", True),
    ("wacc", "Ставка дисконтування (WACC, гривня)", 0.18, "частина 1", True),
    ("vc_rate", "Ставка венчурного ризику (Series A)", 0.35, "типово 30-40 % для ранньої стадії", False),
    ("tv_g", "Зростання в термінальній вартості", 0.03, "частка на рік", False),
]
r = 5
for item in rows:
    if item[1] is None:
        put(ws, f"A{r}", item[0], BOLD)
        r += 1
        continue
    key, name, val, unit, key_flag = item
    put(ws, f"A{r}", name)
    c = put(ws, f"B{r}", val, BLUE, fill=KEY_FILL if key_flag else None)
    c.number_format = PCT if isinstance(val, float) and val < 1 and key not in ("api_call",) else (NUM2 if isinstance(val, float) and val < 100 else NUM)
    put(ws, f"C{r}", unit)
    AS[key] = f"Assumptions!$B${r}"
    r += 1
ws.column_dimensions["A"].width = 56
ws.column_dimensions["B"].width = 14
ws.column_dimensions["C"].width = 70

# =========================================================================================== Core Business
cb = wb.create_sheet("Core Business")
put(cb, "A1", "Core Business: фінансова модель частини 1 (млн грн, номінальні ціни)", TITLE)
put(cb, "A2", SRC_P1)
years = A["years"]
header(cb, 4, ["млн грн"] + [str(y) for y in years] + ["Разом"])
P1 = A["p1"]
streams = [k for k in P1 if k.startswith(("Shared", "Software", "Hardware", "Data"))]
opex_items = ["Зв'язок NB-IoT", "Хмара і ПЗ", "Обслуговування обладнання", "Персонал", "Підтримка мешканців",
              "Збір платежів і безнадійні борги (B2B2C)", "Собівартість субобліку B2B", "Адмін., продажі, тендери"]
CB = {}
r = 5
for name in ["Економія водоканалів"] + streams + ["Дохід", "Дохід грошовий"] + opex_items + ["Операційні витрати", "EBITDA", "Амортизація", "Податок", "Capex", "FCF"]:
    put(cb, f"A{r}", name, BOLD if name in ("Дохід", "EBITDA", "FCF") else None)
    for j, v in enumerate(P1[name]):
        put(cb, f"{L(2 + j)}{r}", v, BLUE, NUM1)
    put(cb, f"{L(2 + len(years))}{r}", f"=SUM(B{r}:{L(1 + len(years))}{r})", fmt=NUM1, fill=TOTAL_FILL)
    CB[name] = r
    r += 1
cb.cell(row=CB["Економія водоканалів"], column=1).comment = Comment(SRC_P1, "AquaSense model")
put(cb, f"A{r}", "Перевірка: сума потоків - дохід (має бути 0)")
first, last = CB[streams[0]], CB[streams[-1]]
for j in range(len(years)):
    col = L(2 + j)
    put(cb, f"{col}{r}", f"=ROUND(SUM({col}{first}:{col}{last})-{col}{CB['Дохід']},1)", fmt=NUM1)
CB["check"] = r
r += 1
put(cb, f"A{r}", "Накопичений FCF", BOLD)
for j in range(len(years)):
    col = L(2 + j)
    put(cb, f"{col}{r}", f"=SUM($B${CB['FCF']}:{col}{CB['FCF']})", fmt=NUM1)
CB["cum"] = r
r += 1
put(cb, f"A{r}", "EBITDA-маржа")
for j in range(len(years)):
    col = L(2 + j)
    put(cb, f"{col}{r}", f"=IF({col}{CB['Дохід']}=0,0,{col}{CB['EBITDA']}/{col}{CB['Дохід']})", fmt=PCT)
r += 2
lastcol = L(1 + len(years))
put(cb, f"A{r}", "NPV при WACC, млн грн", BOLD)
put(cb, f"B{r}", f"=NPV({AS['wacc']},B{CB['FCF']}:{lastcol}{CB['FCF']})", GREEN, NUM1)
CB["npv"] = r
put(cb, f"A{r + 1}", "IRR", BOLD)
put(cb, f"B{r + 1}", f"=IRR(B{CB['FCF']}:{lastcol}{CB['FCF']})", fmt=PCT)
CB["irr"] = r + 1
put(cb, f"A{r + 2}", "Пікова потреба у фінансуванні, млн грн", BOLD)
put(cb, f"B{r + 2}", f"=-MIN(B{CB['cum']}:{lastcol}{CB['cum']})", fmt=NUM1)
put(cb, f"A{r + 3}", "Дохід від даних 2028-2029: частина 1 / уточнено частиною 2, млн грн", BOLD)
put(cb, f"B{r + 3}", f"=C{CB['Data: знеособлена аналітика']}+D{CB['Data: знеособлена аналітика']}", fmt=NUM1)
put(cb, f"C{r + 3}", "='Data Monetization'!Z31/1000000", GREEN, NUM1)
cb.column_dimensions["A"].width = 52
for j in range(len(years) + 1):
    cb.column_dimensions[L(2 + j)].width = 10
cb.freeze_panes = "B5"

# =========================================================================================== Data Monetization
dm = wb.create_sheet("Data Monetization")
put(dm, "A1", "Data Monetization: прогноз на 24 місяці (січень 2028 - грудень 2029), грн", TITLE)
put(dm, "A2", "Обсяги (сині) - припущення плану продажів; ціни і витрати - на аркуші Assumptions. Ряд 48 - дохід ядра з частини 1, розподілений помісячно.")
labels = A["labels"]
header(dm, 3, ["Показник"] + labels + ["24 міс."])
NM = 24
cols = [L(2 + i) for i in range(NM)]
TOT = L(2 + NM)          # Z


def row_inputs(rr, name, values, fmt=NUM, comment=None):
    put(dm, f"A{rr}", name, comment=comment)
    for i, v in enumerate(values):
        put(dm, f"{cols[i]}{rr}", v, BLUE, fmt)


def row_formula(rr, name, f, fmt=NUM, total="sum", bold=False):
    put(dm, f"A{rr}", name, BOLD if bold else None)
    for i, c in enumerate(cols):
        put(dm, f"{c}{rr}", "=" + f(c, i), fmt=fmt)
    if total == "sum":
        put(dm, f"{TOT}{rr}", f"=SUM(B{rr}:{cols[-1]}{rr})", fmt=fmt, fill=TOTAL_FILL)
    elif total:
        put(dm, f"{TOT}{rr}", total, fmt=fmt, fill=TOTAL_FILL)


V = A["vol"]
row_inputs(4, "Місяць №", list(range(1, NM + 1)))
row_formula(5, "Індекс цін (інфляція з 2-го року)", lambda c, i: f"(1+{AS['infl']})^INT(({c}4-1)/12)", NUM2, total=None)
put(dm, "A6", "Обсяги", BOLD)
row_inputs(7, "Страховиків-клієнтів", V["insurers"], comment="План продажів: 1 пілот з квітня 2028, 4 страховики до кінця 2029")
row_inputs(8, "Коефіцієнт ціни (пілотна знижка 50 % перші 6 міс.)", A["pilot_discount"], NUM2)
row_inputs(9, "Оцінок будинків на місяць", V["scores"], comment="Полісники зі згодою на передачу балу ризику")
row_inputs(10, "Керуючих компаній / ОСББ-платформ", V["pm"])
row_inputs(11, "Водоканалів (бенчмаркінг)", V["utilities"])
row_inputs(12, "Примірників річного звіту", A["report_copies"])
row_inputs(13, "Замовних досліджень", A["custom"])
row_inputs(14, "Ліцензій на дані районів", A["licenses"])
row_inputs(15, "Звітів для девелоперів", A["dev_reports"])
row_inputs(16, "Дослідницьке партнерство активне (1/0)", A["research"])
row_inputs(17, "Озеро даних, ГБ", A["storage_gb"])
row_formula(18, "API-викликів на місяць", lambda c, i: f"{c}9+{c}10*{AS['pm_calls']}+{c}11*{AS['ut_calls']}")
row_inputs(19, "Команда даних, FTE", A["team_fte"], NUM1)
row_inputs(20, "Разові витрати: DPIA, аудит, політики (грн)", [v * 1e6 for v in A["one_off"]])
put(dm, "A21", "Дохід", BOLD)
row_formula(22, "A: платформа страховиків", lambda c, i: f"{c}7*{AS['ins_fee']}*{c}5*{c}8")
row_formula(23, "A: оцінки будинків (за виклик)", lambda c, i: f"{c}9*{AS['score_price']}*{c}5")
row_formula(24, "A: підписки керуючих компаній", lambda c, i: f"{c}10*{AS['pm_fee']}*{c}5")
row_formula(25, "B: бенчмаркінг для водоканалів", lambda c, i: f"{c}11*{AS['ut_fee']}*{c}5")
row_formula(26, "B: річний звіт", lambda c, i: f"{c}12*{AS['report_price']}*{c}5")
row_formula(27, "B: замовні дослідження", lambda c, i: f"{c}13*{AS['custom_price']}*{c}5")
row_formula(28, "C: ліцензії на дані районів", lambda c, i: f"{c}14*{AS['license_price']}*{c}5")
row_formula(29, "C: звіти для девелоперів", lambda c, i: f"{c}15*{AS['dev_price']}*{c}5")
row_formula(30, "C: дослідницьке партнерство", lambda c, i: f"{c}16*{AS['research_annual']}/12")
row_formula(31, "Дохід від даних", lambda c, i: f"SUM({c}22:{c}30)", bold=True)
row_formula(32, "  A. AquaRisk Score API", lambda c, i: f"SUM({c}22:{c}24)")
row_formula(33, "  B. Network Intelligence", lambda c, i: f"SUM({c}25:{c}27)")
row_formula(34, "  C. Urban Demand Insights", lambda c, i: f"SUM({c}28:{c}30)")
put(dm, "A35", "Собівартість (інфраструктура даних)", BOLD)
row_formula(36, "Зберігання", lambda c, i: f"{c}17*{AS['storage_price']}")
row_formula(37, "Обчислення: агрегація, ML, анонімізація", lambda c, i: f"{AS['compute_base']}+{AS['compute_step']}*({c}4-1)")
row_formula(38, "API-шлюз і виклики", lambda c, i: f"{AS['api_base']}+{c}18*{AS['api_call']}")
row_formula(39, "Приватність, моніторинг, безпека", lambda c, i: f"{AS['privacy']}")
row_formula(40, "Частка реселерам", lambda c, i: f"{c}24*{AS['partner_share']}")
row_formula(41, "Собівартість разом", lambda c, i: f"SUM({c}36:{c}40)", bold=True)
row_formula(42, "Валовий прибуток", lambda c, i: f"{c}31-{c}41", bold=True)
row_formula(43, "Валова маржа", lambda c, i: f"IF({c}31=0,0,{c}42/{c}31)", PCT, total=f"=IF({TOT}31=0,0,{TOT}42/{TOT}31)")
row_formula(44, "Команда даних", lambda c, i: f"{c}19*{AS['fte_cost']}*(1+{AS['wage_g']})^INT(({c}4-1)/12)")
row_formula(45, "Разові витрати", lambda c, i: f"{c}20")
row_formula(46, "Внесок у прибуток", lambda c, i: f"{c}42-{c}44-{c}45", bold=True)
row_formula(47, "Накопичений внесок", lambda c, i: f"SUM($B$46:{c}46)", total=None)
row_inputs(48, "Дохід ядра (частина 1), грн", [v * 1e6 for v in A["core_rev"]], comment=SRC_P1 + "; річний дохід 2028-2029 без даних, розподілений з наростанням 6 % на місяць")
put(dm, f"{TOT}48", "=SUM(B48:Y48)", fmt=NUM, fill=TOTAL_FILL)
row_formula(49, "Частка даних у загальному доході", lambda c, i: f"IF({c}31+{c}48=0,0,{c}31/({c}31+{c}48))", PCT, total=f"={TOT}31/({TOT}31+{TOT}48)")
put(dm, "A51", "Підсумок 24 міс.", BOLD)
put(dm, "A52", "ROI продуктів даних: (валовий прибуток - інвестиції в команду і разові) / інвестиції")
put(dm, "B52", f"=({TOT}42-({TOT}44+{TOT}45))/({TOT}44+{TOT}45)", fmt=PCT)
put(dm, "A53", "ROI ядра за 2028-2029: (EBITDA - capex) / capex")
put(dm, "B53", f"=('Core Business'!C{CB['EBITDA']}+'Core Business'!D{CB['EBITDA']}-'Core Business'!C{CB['Capex']}-'Core Business'!D{CB['Capex']})/('Core Business'!C{CB['Capex']}+'Core Business'!D{CB['Capex']})", GREEN, PCT)
put(dm, "A54", "Дохід від даних 2028 / 2029, млн грн")
put(dm, "B54", "=SUM(B31:M31)/1000000", fmt=NUM2)
put(dm, "C54", "=SUM(N31:Y31)/1000000", fmt=NUM2)
put(dm, "A55", "Перший місяць накопиченого внеску >= 0")
put(dm, "B55", f"=IFERROR(INDEX($B$3:$Y$3,MATCH(TRUE,INDEX($B$47:$Y$47>=0,0),0)),\"не досягнуто\")")
dm.column_dimensions["A"].width = 52
for c in cols + [TOT]:
    dm.column_dimensions[c].width = 11
dm.freeze_panes = "B4"

# =========================================================================================== AARRR
aa = wb.create_sheet("AARRR")
put(aa, "A1", "AARRR: канали залучення і юніт-економіка", TITLE)
put(aa, "A3", "Acquisition: мешканці (B2B2C, підписка)", BOLD)
header(aa, 4, ["Канал", "Бюджет, грн/міс.", "CAC, грн", "Нових підписників / міс.", "Припущення конверсії", "KPI"])
r = 5
for ch, b, cac, conv, kpi in A["ch_res"]:
    put(aa, f"A{r}", ch)
    put(aa, f"B{r}", b, BLUE, NUM)
    put(aa, f"C{r}", cac, BLUE, NUM)
    put(aa, f"D{r}", f"=IF(C{r}=0,0,B{r}/C{r})", fmt=NUM)
    put(aa, f"E{r}", conv, wrap=True)
    put(aa, f"F{r}", kpi, wrap=True)
    r += 1
put(aa, f"A{r}", "Разом / змішаний CAC", BOLD)
put(aa, f"B{r}", f"=SUM(B5:B{r - 1})", fmt=NUM)
put(aa, f"D{r}", f"=SUM(D5:D{r - 1})", fmt=NUM)
put(aa, f"C{r}", f"=IF(D{r}=0,0,B{r}/D{r})", fmt=NUM)
tr = r
r += 2
put(aa, f"A{r}", "Юніт-економіка підписника", BOLD)
put(aa, f"A{r + 1}", "Валовий прибуток на підписника, грн/міс.")
put(aa, f"B{r + 1}", f"={AS['sub_price']}*(1-{AS['collect']}-{AS['baddebt']})-{AS['nbiot']}-{AS['cloud_ep']}-{AS['support_ep']}", GREEN, NUM2)
put(aa, f"A{r + 2}", "Строк життя, міс.")
put(aa, f"B{r + 2}", f"=MIN(1/{AS['churn']},{AS['life_cap']})", GREEN, NUM1)
put(aa, f"A{r + 3}", "LTV після податку, грн")
put(aa, f"B{r + 3}", f"=B{r + 1}*B{r + 2}*(1-{AS['tax']})", GREEN, NUM)
put(aa, f"A{r + 4}", "LTV:CAC")
put(aa, f"B{r + 4}", f"=IF(C{tr}=0,0,B{r + 3}/C{tr})", fmt=MULT)
put(aa, f"A{r + 5}", "Окупність CAC, міс.")
put(aa, f"B{r + 5}", f"=IF(B{r + 1}=0,0,C{tr}/B{r + 1})", fmt=NUM1)
r += 7
put(aa, f"A{r}", "Acquisition: водоканали (B2G, контракти shared savings)", BOLD)
header(aa, r + 1, ["Канал", "Бюджет, грн/міс.", "CAC на контракт, млн грн", "", "Конверсія", "KPI"])
r += 2
for ch, b, cac, conv, kpi in A["ch_ut"]:
    put(aa, f"A{r}", ch)
    put(aa, f"B{r}", b, BLUE, NUM)
    put(aa, f"C{r}", cac, BLUE, NUM1)
    put(aa, f"E{r}", conv, wrap=True)
    put(aa, f"F{r}", kpi, wrap=True)
    r += 1
r += 1
put(aa, f"A{r}", "Retention: цілі когорт застосунку (частка активних)", BOLD)
header(aa, r + 1, list(A["cohort"].keys()), start=2)
put(aa, f"A{r + 2}", "Ціль")
for j, v in enumerate(A["cohort"].values()):
    put(aa, f"{L(2 + j)}{r + 2}", v, BLUE, PCT)
for col, wdt in zip("ABCDEF", (52, 16, 16, 18, 44, 40)):
    aa.column_dimensions[col].width = wdt

# =========================================================================================== Hiring
hi = wb.create_sheet("Hiring")
put(hi, "A1", "Hiring plan: 24 місяці (січень 2027 - грудень 2028)", TITLE)
header(hi, 3, ["Відділ", "Роль", "Місяць найму (1-24)"])
r = 4
for d, role, m in A["hires"]:
    put(hi, f"A{r}", d)
    put(hi, f"B{r}", role)
    put(hi, f"C{r}", m + 1, BLUE)
    r += 1
lr = r - 1
r += 1
gh = r
header(hi, gh, ["Відділ / місяць"] + A["ops_labels"] + ["Зарплата з податками, грн/міс.", "Бюджет 24 міс., млн грн"])
put(hi, f"A{gh + 1}", "Місяць №")
for i in range(24):
    put(hi, f"{L(2 + i)}{gh + 1}", i + 1, BLUE)
r = gh + 2
first_d = r
for d, sal in A["sal"].items():
    put(hi, f"A{r}", d)
    for i in range(24):
        c = L(2 + i)
        put(hi, f"{c}{r}", f'=COUNTIFS($A$4:$A${lr},$A{r},$C$4:$C${lr},"<="&{c}${gh + 1})', fmt=NUM)
    put(hi, f"Z{r}", sal, BLUE, NUM)
    put(hi, f"AA{r}", f"=(SUM(B{r}:M{r})+SUM(N{r}:Y{r})*(1+{AS['wage_g']}))*Z{r}/1000000", fmt=NUM1)
    r += 1
put(hi, f"A{r}", "Разом", BOLD)
for i in range(24):
    c = L(2 + i)
    put(hi, f"{c}{r}", f"=SUM({c}{first_d}:{c}{r - 1})", fmt=NUM, bold=True)
put(hi, f"AA{r}", f"=SUM(AA{first_d}:AA{r - 1})", fmt=NUM1, fill=TOTAL_FILL)
hi.column_dimensions["A"].width = 26
hi.column_dimensions["B"].width = 34
hi.column_dimensions["Z"].width = 16
hi.column_dimensions["AA"].width = 14

# =========================================================================================== Funding
fu = wb.create_sheet("Funding")
put(fu, "A1", "Funding: помісячний cash flow 2027-2030 (млн грн)", TITLE)
put(fu, "A2", "FCF і capex обладнання - з частини 1, розподілені по місяцях; кредит SPV покриває частку обладнання; раунди - у таблиці праворуч.")
header(fu, 4, ["Раунд", "Рік", "Місяць (1-12)", "$ млн", "Курс", "млн грн"], start=11)
RND = {}
r = 5
for name, (y, m, usd) in A["rounds"].items():
    put(fu, f"K{r}", name)
    put(fu, f"L{r}", y, BLUE)
    put(fu, f"M{r}", m + 1, BLUE)
    put(fu, f"N{r}", usd, BLUE, NUM2)
    put(fu, f"O{r}", f"=ROUND({AS['fx2027']}*(1+{AS['fx_g']})^(L{r}-2027),1)", GREEN, NUM1)
    put(fu, f"P{r}", f"=N{r}*O{r}", fmt=NUM1)
    RND[(y, m)] = f"$P${r}"
    RND[name] = r
    r += 1
put(fu, f"K{r + 1}", "Початкові кошти на січень 2027 (Pre-seed - витрати до 2027)", BOLD)
put(fu, f"P{r + 1}", f"=P{RND['Pre-seed']}-{AS['init_cash_other']}", fmt=NUM1)
init = f"$P${r + 1}"
header(fu, 4, ["Місяць", "FCF (ч. 1)", "Capex обладнання", "Капітал", "Кредит SPV", "Відсотки", "Борг", "Залишок коштів"])
r = 5
for i, lab in enumerate(A["fund_labels"]):
    y, m = 2027 + i // 12, i % 12
    put(fu, f"A{r}", lab)
    put(fu, f"B{r}", A["fund_fcf"][i], BLUE, NUM1)
    put(fu, f"C{r}", A["fund_hw"][i], BLUE, NUM1)
    put(fu, f"D{r}", f"={RND[(y, m)]}" if (y, m) in RND else 0, BLACK if (y, m) in RND else BLUE, NUM1)
    put(fu, f"E{r}", f"=MAX(0,C{r})*{AS['debt_share']}", fmt=NUM1)
    put(fu, f"F{r}", "=0" if i == 0 else f"=G{r - 1}*{AS['rate']}/12", fmt=NUM2)
    put(fu, f"G{r}", f"=E{r}" if i == 0 else f"=G{r - 1}+E{r}", fmt=NUM1)
    put(fu, f"H{r}", f"={init}+B{r}+E{r}-F{r}+D{r}" if i == 0 else f"=H{r - 1}+B{r}+E{r}-F{r}+D{r}", fmt=NUM1)
    r += 1
lastf = r - 1
put(fu, f"K{r - 8}", "Мінімальний залишок коштів, млн грн", BOLD)
put(fu, f"P{r - 8}", f"=MIN(H5:H{lastf})", fmt=NUM1)
put(fu, f"K{r - 7}", "Місяць мінімуму", BOLD)
put(fu, f"P{r - 7}", f"=INDEX(A5:A{lastf},MATCH(P{r - 8},H5:H{lastf},0))")
put(fu, f"K{r - 6}", "Залишок на кінець 2030, млн грн", BOLD)
put(fu, f"P{r - 6}", f"=H{lastf}", fmt=NUM1)
put(fu, f"K{r - 5}", "Борг SPV на кінець 2030, млн грн", BOLD)
put(fu, f"P{r - 5}", f"=G{lastf}", fmt=NUM1)
put(fu, f"K{r - 4}", "Відсотки за 2027-2030, млн грн", BOLD)
put(fu, f"P{r - 4}", f"=SUM(F5:F{lastf})", fmt=NUM1)
put(fu, f"K{r - 3}", "Капітал разом, $ млн", BOLD)
put(fu, f"P{r - 3}", f"=SUM(N5:N{4 + len(A['rounds'])})", fmt=NUM2)
for col, wdt in zip("ABCDEFGH", (10, 12, 14, 10, 11, 10, 10, 14)):
    fu.column_dimensions[col].width = wdt
fu.column_dimensions["K"].width = 46
fu.freeze_panes = "B5"

# =========================================================================================== Valuation
va = wb.create_sheet("Valuation")
put(va, "A1", "Valuation: оцінка вартості (млн грн)", TITLE)
yrs_cols = {y: L(2 + j) for j, y in enumerate(years)}
put(va, "A3", "Дохід 2033 (Core Business)")
put(va, "B3", f"='Core Business'!{yrs_cols[2033]}{CB['Дохід']}", GREEN, NUM1)
put(va, "A4", "EBITDA 2033 (Core Business)")
put(va, "B4", f"='Core Business'!{yrs_cols[2033]}{CB['EBITDA']}", GREEN, NUM1)
put(va, "A5", "Курс 2033, грн/$")
put(va, "B5", f"=ROUND({AS['fx2027']}*(1+{AS['fx_g']})^6,1)", GREEN, NUM1)
header(va, 7, ["Сценарій", "Низький", "Середній", "Високий"])
put(va, "A8", "Ставка дисконтування")
for c, v in zip("BCD", (0.22, 0.18, 0.16)):
    put(va, f"{c}8", v, BLUE, PCT)
put(va, "A9", "Частка поновлених контрактів після 2036 р.")
for c, v in zip("BCD", (0.3, 0.5, 0.7)):
    put(va, f"{c}9", v, BLUE, PCT)
put(va, "A10", "Мультиплікатор EV/Revenue")
for c, v in zip("BCD", (2.0, 3.0, 4.5)):
    put(va, f"{c}10", v, BLUE, MULT)
put(va, "A11", "Мультиплікатор EV/EBITDA")
for c, v in zip("BCD", (6.0, 9.0, 12.0)):
    put(va, f"{c}11", v, BLUE, MULT)
header(va, 13, ["FCF (Core Business)", "Рік", "FCF", "PV низький", "PV середній", "PV високий"])
r = 14
for y in range(2033, 2041):
    put(va, f"A{r}", "FCF")
    put(va, f"B{r}", str(y))
    put(va, f"C{r}", f"='Core Business'!{yrs_cols[y]}{CB['FCF']}", GREEN, NUM1)
    for k, c in zip("DEF", "BCD"):
        put(va, f"{k}{r}", f"=C{r}/(1+{c}$8)^({y}-2033+1)", fmt=NUM1)
    r += 1
lastv = r - 1
fcf2036 = f"'Core Business'!{yrs_cols[2036]}{CB['FCF']}"
put(va, f"A{r + 1}", "PV FCF 2033-2040")
put(va, f"A{r + 2}", "PV термінальної вартості (поновлення контрактів з 2036 р.)")
put(va, f"A{r + 3}", "DCF", BOLD)
put(va, f"A{r + 4}", "Revenue multiple", BOLD)
put(va, f"A{r + 5}", "EV/EBITDA", BOLD)
put(va, f"A{r + 6}", "Середнє трьох методів, млн грн", BOLD)
put(va, f"A{r + 7}", "Середнє, $ млн", BOLD)
for k, c in zip("DEF", "BCD"):
    put(va, f"{c}{r + 1}", f"=SUM({k}14:{k}{lastv})", fmt=NUM)
    put(va, f"{c}{r + 2}", f"={fcf2036}*{c}9*(1+{AS['tv_g']})/({c}8-{AS['tv_g']})/(1+{c}8)^(2036-2033+1)", fmt=NUM)
    put(va, f"{c}{r + 3}", f"={c}{r + 1}+{c}{r + 2}", fmt=NUM, bold=True)
    put(va, f"{c}{r + 4}", f"=$B$3*{c}10", fmt=NUM, bold=True)
    put(va, f"{c}{r + 5}", f"=$B$4*{c}11", fmt=NUM, bold=True)
    put(va, f"{c}{r + 6}", f"=AVERAGE({c}{r + 3}:{c}{r + 5})", fmt=NUM, bold=True)
    put(va, f"{c}{r + 7}", f"={c}{r + 6}/$B$5", fmt=NUM, bold=True)
r += 9
put(va, f"A{r}", "Series A (березень 2029)", BOLD)
put(va, f"A{r + 1}", "DCF на 2029 р. за ставкою венчурного ризику, $ млн")
terms = "+".join(f"'Core Business'!{yrs_cols[y]}{CB['FCF']}/(1+{AS['vc_rate']})^({y}-2029+1)" for y in range(2029, 2041))
put(va, f"B{r + 1}", f"=({terms}+{fcf2036}*0.5*(1+{AS['tv_g']})/({AS['vc_rate']}-{AS['tv_g']})/(1+{AS['vc_rate']})^(2036-2029+1))/ROUND({AS['fx2027']}*(1+{AS['fx_g']})^2,1)", fmt=NUM2)
put(va, f"A{r + 2}", "Дохід 2028 x 6 (мультиплікатор ранньої IoT / SaaS-компанії), $ млн")
put(va, f"B{r + 2}", f"='Core Business'!{yrs_cols[2028]}{CB['Дохід']}*6/ROUND({AS['fx2027']}*(1+{AS['fx_g']})^2,1)", GREEN, NUM2)
put(va, f"A{r + 3}", "Pre-money (середнє), $ млн", BOLD)
put(va, f"B{r + 3}", f"=ROUND(AVERAGE(B{r + 1}:B{r + 2}),1)", fmt=NUM2)
put(va, f"A{r + 4}", "Інвестиція Series A, $ млн")
put(va, f"B{r + 4}", f"=Funding!N{RND['Series A']}", GREEN, NUM2)
put(va, f"A{r + 5}", "Post-money, $ млн")
put(va, f"B{r + 5}", f"=B{r + 3}+B{r + 4}", fmt=NUM2)
put(va, f"A{r + 6}", "Частка інвестора Series A")
put(va, f"B{r + 6}", f"=B{r + 4}/B{r + 5}", fmt=PCT)
r += 8
put(va, f"A{r}", "Порівняльні компанії (орієнтовні мультиплікатори, перевірити в PitchBook / звітах компаній)", BOLD)
header(va, r + 1, ["Компанія", "Сегмент", "EV/Revenue", "EV/EBITDA", "Примітка"])
for j, row in enumerate(A["comps"]):
    for k, v in enumerate(row):
        put(va, f"{L(1 + k)}{r + 2 + j}", v)
va.column_dimensions["A"].width = 60
for c in "BCDEF":
    va.column_dimensions[c].width = 16

# =========================================================================================== Metrics
me = wb.create_sheet("Metrics")
put(me, "A1", "Metrics: визначення 30 метрик (North Star, KPI, операційні)", TITLE)
MH = ["ID", "Рівень", "Категорія", "Метрика", "Визначення", "Формула", "Джерело даних", "Ціль", "Власник", "Перегляд", "Червоний", "Жовтий", "Зелений"]
header(me, 3, MH)
METRICS = json.loads((ROOT / "model" / "metrics.json").read_text(encoding="utf-8"))
for i, m in enumerate(METRICS):
    for j, k in enumerate(MH):
        put(me, f"{L(1 + j)}{4 + i}", m[k], wrap=True)
for col, wdt in zip("ABCDEFGHIJKLM", (6, 10, 14, 30, 40, 40, 26, 26, 14, 12, 16, 16, 16)):
    me.column_dimensions[col].width = wdt
me.freeze_panes = "E4"

# =========================================================================================== Data Inventory
di = wb.create_sheet("Data Inventory")
put(di, "A1", "Data inventory: дані AquaSense, класифікація, цінність, GDPR / CCPA", TITLE)
header(di, 3, A["inv_hdr"])
for i, row in enumerate(A["inventory"]):
    for j, v in enumerate(row):
        put(di, f"{L(1 + j)}{4 + i}", v, wrap=True)
for col, wdt in zip("ABCDEFGHIJK", (12, 28, 34, 22, 16, 11, 11, 32, 30, 22, 46)):
    di.column_dimensions[col].width = wdt
di.freeze_panes = "C4"

for sh in wb.worksheets:
    sh.sheet_view.showGridLines = True
wb.save(OUT)
print("saved", OUT)
