"""Макети 4 дашбордів (HTML -> PNG через Playwright). Значення - з моделі на грудень 2028 р. (results/part2.json).

python dashboards/build_dashboards.py   ->  dashboards/*.html (далі render.js робить PNG)
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
D = json.loads((ROOT / "results" / "part2.json").read_text(encoding="utf-8"))
OUTD = ROOT / "dashboards"

CSS = """
*{box-sizing:border-box} body{margin:0;background:#f3f5f8;font:13px/1.4 'Segoe UI',Arial,sans-serif;color:#1c2433}
header{display:flex;justify-content:space-between;align-items:center;background:#0f2a4a;color:#fff;padding:12px 20px}
header b{font-size:17px} header span{opacity:.75}
main{padding:14px 18px;display:grid;gap:12px}
.row{display:grid;gap:12px} .k6{grid-template-columns:repeat(6,1fr)} .k4{grid-template-columns:repeat(4,1fr)} .c2{grid-template-columns:1.4fr 1fr} .c3{grid-template-columns:repeat(3,1fr)}
.card{background:#fff;border:1px solid #e3e7ee;border-radius:10px;padding:12px 14px}
.kpi b{display:block;font-size:24px;margin:2px 0} .kpi small{color:#667085} .kpi .t{font-size:12px;color:#667085}
.g{color:#2e7d32} .y{color:#c77700} .r{color:#c62828}
.dot{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:6px} .dg{background:#2e7d32} .dy{background:#e6a100} .dr{background:#c62828}
h3{margin:0 0 8px;font-size:13px;color:#475467;text-transform:uppercase;letter-spacing:.03em}
table{width:100%;border-collapse:collapse} td,th{padding:5px 6px;border-bottom:1px solid #eef1f5;text-align:left} th{color:#667085;font-weight:600;font-size:12px}
.bar{height:16px;background:#1f6feb;border-radius:3px} .muted{color:#667085}
svg{width:100%;height:150px}
"""


def kpi(title, value, sub, status):
    return f'<div class="card kpi"><div class="t"><span class="dot d{status}"></span>{title}</div><b>{value}</b><small>{sub}</small></div>'


def line(points, labels, target=None, color="#1f6feb", h=150):
    W, H = 520, h
    mx = max(points + (target or [])) * 1.15
    x = lambda i: 30 + i * (W - 40) / (len(points) - 1)  # noqa: E731
    y = lambda v: H - 22 - v / mx * (H - 34)  # noqa: E731
    poly = " ".join(f"{x(i):.0f},{y(v):.0f}" for i, v in enumerate(points))
    tpoly = " ".join(f"{x(i):.0f},{y(v):.0f}" for i, v in enumerate(target)) if target else ""
    lab = "".join(f'<text x="{x(i):.0f}" y="{H - 6}" font-size="10" text-anchor="middle" fill="#667085">{t}</text>' for i, t in enumerate(labels))
    return (f'<svg viewBox="0 0 {W} {H}" preserveAspectRatio="none">' + (f'<polyline points="{tpoly}" fill="none" stroke="#98a2b3" stroke-dasharray="4 3"/>' if target else "")
            + f'<polyline points="{poly}" fill="none" stroke="{color}" stroke-width="2.5"/>'
            + "".join(f'<circle cx="{x(i):.0f}" cy="{y(v):.0f}" r="3" fill="{color}"/>' for i, v in enumerate(points)) + lab + "</svg>")


def page(name, title, body):
    html = f'<!doctype html><html lang="uk"><meta charset="utf-8"><title>{title}</title><style>{CSS}</style><body>' \
           f'<header><b>AquaSense · {title}</b><span>макет · дані моделі на грудень 2028</span></header><main>{body}</main></body></html>'
    (OUTD / f"{name}.html").write_text(html, encoding="utf-8")


nsm = D["nsm"][:8]
nsm_lab = [k.replace(" 20", "'") for k, _ in nsm]
nsm_v = [v for _, v in nsm]
plan = [round(v * 1.0) for v in nsm_v]
fact = [round(v * f) for v, f in zip(nsm_v, (0.9, 0.95, 1.02, 0.97, 1.0, 1.04, 0.98, 1.01))]   # ілюстративний факт для макета

# ------------------------------------------------------------------------------- Executive
exec_body = f"""
<div class="row k6">
{kpi("North Star: перевірена економія води", f"{fact[-1]} тис. м3/міс.", f"план {plan[-1]} · 101 %", "g")}
{kpi("ARR", "116 млн грн", "план 115 · +318 % YoY", "g")}
{kpi("Залишок коштів", "30.2 млн грн", "runway 20 міс. (після bridge)", "g")}
{kpi("NRW пілотного міста", "36.2 %", "база 42 % · ціль 2029: 29 %", "g")}
{kpi("Активні контракти / pipeline", "1 / 3", "місто 2: підписання Q1 2029", "y")}
{kpi("EBITDA 2028", "43.8 млн грн", "маржа 47 %", "g")}
</div>
<div class="row c2">
<div class="card"><h3>North Star: економія води, тис. м3/міс. (факт / план пунктиром)</h3>{line(fact, nsm_lab, plan)}</div>
<div class="card"><h3>Ключові сповіщення</h3><table>
<tr><td><span class="dot dy"></span>Series A: закрити до 03.2029, залишок коштів знижується</td></tr>
<tr><td><span class="dot dg"></span>Доступність даних 98.7 % (ціль 98.5 %)</td></tr>
<tr><td><span class="dot dy"></span>Відтік підписки 1.4 % (ціль 1.2 %)</td></tr>
<tr><td><span class="dot dg"></span>AquaRisk: 2-й страховик підписав пілот</td></tr>
<tr><td><span class="dot dr"></span>Монтаж приватного сектору: 88 % плану тижня</td></tr>
</table></div></div>
<div class="row c3">
<div class="card"><h3>Дохід за потоками 2028, млн грн</h3><table>
<tr><td>Shared savings</td><td>70.1</td><td style="width:45%"><div class="bar" style="width:100%"></div></td></tr>
<tr><td>Розстрочка лічильників</td><td>14.2</td><td><div class="bar" style="width:20%"></div></td></tr>
<tr><td>Дані</td><td>4.6</td><td><div class="bar" style="width:7%"></div></td></tr>
<tr><td>Преміум B2B</td><td>2.8</td><td><div class="bar" style="width:4%"></div></td></tr>
<tr><td>Підписки мешканців</td><td>2.3</td><td><div class="bar" style="width:3%"></div></td></tr></table></div>
<div class="card"><h3>Клієнти</h3><table><tr><td>Водоканалів (контракти)</td><td><b>1</b></td></tr><tr><td>Пристроїв у роботі</td><td><b>27 400</b></td></tr>
<tr><td>Користувачів застосунку</td><td><b>17 470</b></td></tr><tr><td>Платних підписників</td><td><b>5 900</b></td></tr><tr><td>Юросіб з преміум-аналітикою</td><td><b>450</b></td></tr></table></div>
<div class="card"><h3>Гроші</h3><table><tr><td>Спалювання за міс. (з кредитом)</td><td><b>2.4 млн грн</b></td></tr><tr><td>Борг SPV</td><td><b>168 млн грн</b></td></tr>
<tr><td>Капітал залучено</td><td><b>$3.3 млн</b></td></tr><tr><td>Rule of 40</td><td><b>365 %</b> <span class="muted">(ріст 314 % + маржа 47 %)</span></td></tr></table></div>
</div>"""
page("executive", "Executive dashboard", exec_body)

# ------------------------------------------------------------------------------- Product
coh = [("Березень 2028", [72, 58, 47, 40]), ("Травень 2028", [74, 60, 49, 42]), ("Липень 2028", [73, 61, 50, 43]), ("Вересень 2028", [76, 63, 52, None]), ("Листопад 2028", [77, 64, None, None])]
heat = "".join(f"<tr><td>{c}</td>" + "".join(
    f'<td style="background:rgba(31,111,235,{(v or 0) / 100:.2f});color:{"#fff" if (v or 0) > 50 else "#1c2433"};text-align:center">{"" if v is None else str(v) + " %"}</td>' for v in vals) + "</tr>" for c, vals in coh)
prod_body = f"""
<div class="row k6">
{kpi("Activation (перший графік до 15 хв)", "74 %", "ціль 70 %", "g")}
{kpi("Час до першої цінності", "9 хв", "медіана від QR до графіка", "g")}
{kpi("DAU / MAU", "23 %", "ціль 25 %", "y")}
{kpi("MAU", "12 900", "+9 % MoM", "g")}
{kpi("Доступність даних", "98.7 %", "пакети за добу", "g")}
{kpi("Реакція на протікання до 1 год", "64 %", "ціль 60 %", "g")}
</div>
<div class="row c2">
<div class="card"><h3>Retention когорт застосунку (D1 / D7 / D30 / D90)</h3><table><tr><th>Когорта</th><th>D1</th><th>D7</th><th>D30</th><th>D90</th></tr>{heat}</table>
<p class="muted">Ціль: 72 / 58 / 47 / 40 %. Тижневий звіт про споживання з 07.2028 підняв D30 на 3 п.п.</p></div>
<div class="card"><h3>Використання функцій (частка MAU)</h3><table>
<tr><td>Погодинний графік</td><td>81 %</td><td style="width:45%"><div class="bar" style="width:81%"></div></td></tr>
<tr><td>Прогноз рахунку</td><td>57 %</td><td><div class="bar" style="width:57%"></div></td></tr>
<tr><td>Сповіщення про протікання (увімкнено)</td><td>66 %</td><td><div class="bar" style="width:66%"></div></td></tr>
<tr><td>Порівняння з сусідами</td><td>38 %</td><td><div class="bar" style="width:38%"></div></td></tr>
<tr><td>Оплата в застосунку</td><td>29 %</td><td><div class="bar" style="width:29%"></div></td></tr>
<tr><td>Запрошення сусіда</td><td>9 %</td><td><div class="bar" style="width:9%"></div></td></tr></table></div></div>
<div class="row c3">
<div class="card"><h3>Якість пристроїв</h3><table><tr><td>Перший пакет до 15 хв після монтажу</td><td><b>96 %</b></td></tr><tr><td>Ризик батареї (< 3 р.)</td><td><b>0.6 %</b></td></tr><tr><td>Повторні передачі NB-IoT</td><td><b>4.1 %</b></td></tr></table></div>
<div class="card"><h3>Мережа (водоканал)</h3><table><tr><td>Нових витоків / тиждень на 100 км</td><td><b>2.4</b></td></tr><tr><td>Хибні спрацювання акустики</td><td><b>13 %</b></td></tr><tr><td>Медіана до ремонту</td><td><b>61 год</b></td></tr></table></div>
<div class="card"><h3>Продуктивність платформи</h3><table><tr><td>Затримка API p95</td><td><b>180 мс</b></td></tr><tr><td>Помилки API</td><td><b>0.12 %</b></td></tr><tr><td>Доступність застосунку</td><td><b>99.93 %</b></td></tr></table></div>
</div>"""
page("product", "Product dashboard", prod_body)

# ------------------------------------------------------------------------------- Sales
a = D["aarrr"]
funnel = [("Ліди (водоканали)", 42), ("Зустрічі з директором", 19), ("Пропозиції / ТЕО", 8), ("Тендери Prozorro", 4), ("Підписано", 1)]
fun = "".join(f'<tr><td style="width:40%">{n}</td><td><div class="bar" style="width:{v / 42 * 100:.0f}%"></div></td><td>{v}</td></tr>' for n, v in funnel)
ch = [("Вкладка в рахунок + QR", 45), ("Реферали", 70), ("Страховики", 110), ("Контент / медіа", 150), ("ОСББ", 160), ("Монтажники", 220), ("Соцмережі", 260)]
chs = "".join(f'<tr><td>{n}</td><td>{v} грн</td><td style="width:45%"><div class="bar" style="width:{v / 260 * 100:.0f}%;background:{"#2e9e6b" if v <= 110 else "#e39b2d" if v <= 160 else "#c62828"}"></div></td></tr>' for n, v in ch)
sales_body = f"""
<div class="row k6">
{kpi("Зважений pipeline", "3.4x плану", "нові ARR 2029", "g")}
{kpi("Win rate тендерів", "33 %", "ціль 35 %", "y")}
{kpi("CAC контракту водоканалу", "1.3 млн грн", "цикл угоди 11 міс.", "g")}
{kpi("CAC мешканця (змішаний)", f"{a['cac_res']:.0f} грн", "ціль <= 110", "g")}
{kpi("LTV:CAC мешканця", f"{a['ltv_cac_res']:.1f}x", "ціль >= 10x", "g")}
{kpi("Нових підписників / міс.", "780", "пілотне місто", "g")}
</div>
<div class="row c2">
<div class="card"><h3>Воронка водоканалів (накопичено з 2027)</h3><table>{fun}</table></div>
<div class="card"><h3>CAC мешканця за каналами</h3><table>{chs}</table></div></div>
<div class="row c2">
<div class="card"><h3>Угоди в роботі</h3><table><tr><th>Водоканал</th><th>Етап</th><th>ARR, млн грн</th><th>Ймовірність</th></tr>
<tr><td>Місто 2 (210 тис.)</td><td>погодження інвестпрограми</td><td>110</td><td>70 %</td></tr><tr><td>Місто 3 (150 тис.)</td><td>ТЕО з МФО</td><td>75</td><td>40 %</td></tr>
<tr><td>Місто 4 (250 тис.)</td><td>пілот DMA</td><td>130</td><td>30 %</td></tr><tr><td>Місто 5 (90 тис.)</td><td>перша зустріч</td><td>45</td><td>10 %</td></tr></table></div>
<div class="card"><h3>Win / loss (тендери 2027-2028)</h3><table><tr><td>Виграно</td><td>1</td><td class="muted">кейс пілоту, оплата з економії</td></tr>
<tr><td>Програно: ціна</td><td>1</td><td class="muted">конкурент з продажем обладнання</td></tr><tr><td>Програно: регулятор</td><td>1</td><td class="muted">не погоджена інвестпрограма</td></tr>
<tr><td>Скасовано</td><td>1</td><td class="muted">бюджет міста</td></tr></table></div></div>"""
page("sales", "Sales dashboard", sales_body)

# ------------------------------------------------------------------------------- Customer success
cs_body = f"""
<div class="row k6">
{kpi("Health score пілотного водоканалу", "82 / 100", "доступність, NRW, використання, оплати", "g")}
{kpi("NPS мешканців", "44", "ціль >= 40", "g")}
{kpi("CSAT водоканалу", "4.4 / 5", "квартальне опитування", "g")}
{kpi("Відтік підписки", "1.4 %", "ціль <= 1.2 %", "y")}
{kpi("Підписників під ризиком", "410", "7 % бази", "y")}
{kpi("Звернень / 1 000 користувачів", "25", "чат-бот вирішує 35 %", "g")}
</div>
<div class="row c2">
<div class="card"><h3>NPS мешканців за місяцями</h3>{line([31, 35, 38, 36, 41, 44], ["лип", "сер", "вер", "жов", "лис", "гру"], [40] * 6, "#2e9e6b")}</div>
<div class="card"><h3>Ознаки ризику відтоку (тригери)</h3><table>
<tr><td><span class="dot dr"></span>Не відкривав застосунок 21+ днів</td><td>230</td></tr>
<tr><td><span class="dot dy"></span>Вимкнув сповіщення</td><td>95</td></tr>
<tr><td><span class="dot dy"></span>Прострочена оплата підписки</td><td>60</td></tr>
<tr><td><span class="dot dy"></span>Скарга на показ / рахунок</td><td>25</td></tr>
</table><p class="muted">Дії: push з тижневим звітом, дзвінок після скарги, пропозиція місяця безкоштовно при скасуванні.</p></div></div>
<div class="row c3">
<div class="card"><h3>Звернення за тиждень</h3><table><tr><td>Усього</td><td><b>98</b></td></tr><tr><td>Вирішено ботом</td><td><b>34</b></td></tr><tr><td>Перша відповідь (медіана)</td><td><b>11 хв</b></td></tr></table></div>
<div class="card"><h3>Теми звернень</h3><table><tr><td>Покази / рахунок</td><td>38 %</td></tr><tr><td>Підключення застосунку</td><td>24 %</td></tr><tr><td>Хибне сповіщення про протікання</td><td>14 %</td></tr><tr><td>Оплата</td><td>12 %</td></tr></table></div>
<div class="card"><h3>Водоканал: здоров'я контракту</h3><table><tr><td>Верифікація економії Q3</td><td><span class="dot dg"></span>погоджено</td></tr><tr><td>Оплати shared savings</td><td><span class="dot dg"></span>вчасно</td></tr><tr><td>Відкриті наряди &gt; 72 год</td><td><span class="dot dy"></span>7</td></tr></table></div>
</div>"""
page("customer_success", "Customer Success dashboard", cs_body)
print("ok")
