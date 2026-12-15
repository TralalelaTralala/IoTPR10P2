// Pitch deck AquaSense (18 слайдів) з даних моделей частин 1 і 2.
// node deck/build_deck.js   (NODE_PATH має містити node_modules з pptxgenjs, react-icons, react, react-dom, sharp)
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const md = require("react-icons/md");
const { applyTheme } = require(process.env.PPTX_SKILL + "/scripts/apply_theme.js");

const ROOT = path.resolve(__dirname, "..");
const D = JSON.parse(fs.readFileSync(path.join(ROOT, "results/part2.json"), "utf8"));
const csv = fs.readFileSync(path.join(ROOT, "../IoTPR10/results/cashflow.csv"), "utf8").replace(/^﻿/, "").trim().split(/\r?\n/).map((l) => l.split(";"));
const YEARS = csv[0].slice(1);
const PILOT = JSON.parse(fs.readFileSync(path.join(ROOT, "results/pilot_only.json"), "utf8"));   // сценарій частини 1 «лише пілотне місто»
const P1 = Object.fromEntries(csv.slice(1).map((r) => [r[0], r.slice(1).map((x) => parseFloat(x.replace(",", ".")))]));

const THEME = {
  name: "AquaSense Water",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: { dk1: "1B2631", lt1: "FFFFFF", dk2: "0B3C5D", lt2: "EAF4F6", accent1: "1C7293", accent2: "2BB3C0", accent3: "F2A541",
            accent4: "5D7A8C", accent5: "8FD3D9", accent6: "C8553D", hlink: "1C7293", folHlink: "5D7A8C" },
};
const H = THEME.colors;

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";            // 13.33 x 7.5
pres.title = "AquaSense - pitch deck";
pres.author = "AquaSense";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;

pres.defineSlideMaster({
  title: "Dark title",
  background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 2.3, w: 11.7, h: 1.6, fontSize: 44, bold: true, color: C.background1, valign: "bottom", align: "left" }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 4.05, w: 11.7, h: 1.2, fontSize: 20, color: C.accent2, valign: "top", align: "left" }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "Content",
  background: { color: C.background1 },
  margin: [0.5, 0.6, 0.6, 0.6],
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.85, fontSize: 32, bold: true, color: C.text2, valign: "middle" }, text: "" } },
    { text: { text: "AquaSense · Smart Water Management for Utilities", options: { x: 0.6, y: 7.0, w: 7, h: 0.3, fontSize: 10, color: C.accent4 } } },
  ],
  slideNumber: { x: 12.2, y: 7.0, w: 0.6, h: 0.3, fontSize: 10, color: C.accent4 },
});

async function icon(Comp, color = "FFFFFF") {
  const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(Comp, { color: "#" + color, size: 256 }));
  const buf = await sharp(Buffer.from(svg)).resize(256, 256).png().toBuffer();
  return "image/png;base64," + buf.toString("base64");
}

function iconCircle(slide, data, x, y, d, fill, name) {
  slide.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { color: fill }, objectName: name + " circle" });
  slide.addImage({ data, x: x + d * 0.22, y: y + d * 0.22, w: d * 0.56, h: d * 0.56, objectName: name + " icon" });
}

function card(slide, x, y, w, h, name, fill = C.background2) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.12, fill: { color: fill }, line: { color: fill }, objectName: name });
}

function txt(slide, text, opts) {
  slide.addText(text, { isTextBox: true, fontSize: 14, color: C.text1, valign: "top", ...opts });
}

function stat(slide, x, y, w, big, label, name, color = C.accent1, size = 36) {
  txt(slide, big, { x, y, w, h: 0.9, fontSize: size, bold: true, color, fontFace: THEME.headFontFace, objectName: name + " value", margin: 0 });
  txt(slide, label, { x, y: y + 0.9, w, h: 0.7, fontSize: 13, color: C.accent4, objectName: name + " label", margin: 0 });
}

const chartText = { catAxisLabelColor: H.accent4, valAxisLabelColor: H.accent4, catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt",
  catAxisLabelFontSize: 11, valAxisLabelFontSize: 11, dataLabelFontFace: "+mn-lt", dataLabelFontSize: 11, legendFontFace: "+mn-lt",
  legendFontSize: 11, titleFontFace: "+mn-lt", titleFontSize: 13, titleColor: H.dk2 };
const grid = () => ({ valGridLine: { color: "DCE6EA", size: 0.5 }, catGridLine: { style: "none" } });

const fmt = (x, d = 0) => x.toLocaleString("uk-UA", { minimumFractionDigits: d, maximumFractionDigits: d }).replace(/ /g, " ");

(async () => {
  const I = {
    drop: await icon(md.MdWaterDrop), sensor: await icon(md.MdSensors), ear: await icon(md.MdHearing), grid: await icon(md.MdHub),
    phone: await icon(md.MdPhoneIphone), money: await icon(md.MdPayments), shield: await icon(md.MdShield), chart: await icon(md.MdInsights),
    city: await icon(md.MdLocationCity), bolt: await icon(md.MdBolt), people: await icon(md.MdGroups), flag: await icon(md.MdFlag),
  };

  // 1. Титул --------------------------------------------------------------------------------------------
  pres.addSection({ title: "Вступ" });
  let s = pres.addSlide({ masterName: "Dark title", sectionTitle: "Вступ" });
  s.addText("AquaSense", { placeholder: "title" });
  s.addText("Водоканал платить лише з води, яку ми допомогли зберегти · Series A $4.5 млн, 2029", { placeholder: "body" });
  iconCircle(s, I.drop, 0.8, 0.9, 1.1, C.accent1, "logo");
  s.addNotes("AquaSense - розумне водопостачання для водоканалів за моделлю shared savings. Шукаємо Series A $4.5 млн на вихід у міста 2-4.");

  // 2. Проблема -----------------------------------------------------------------------------------------
  s = pres.addSlide({ masterName: "Content", sectionTitle: "Вступ" });
  s.addText("Водоканали втрачають майже половину води", { placeholder: "title" });
  card(s, 0.6, 1.55, 3.8, 4.9, "problem stat card");
  stat(s, 0.9, 1.9, 3.3, "35-45 %", "необлікованої води (NRW) в українських містах", "nrw ua", C.accent6);
  stat(s, 0.9, 3.55, 3.3, "~23 %", "у середньому в ЄС", "nrw eu");
  stat(s, 0.9, 5.0, 3.3, "0 грн", "вільного capex у водоканалу на розумний облік", "capex", C.text2);
  iconCircle(s, I.bolt, 4.9, 1.7, 0.8, C.accent6, "real losses");
  txt(s, [{ text: "Реальні втрати", options: { bold: true, fontSize: 18, color: C.text2, breakLine: true } },
           { text: "вода витікає з мереж: електроенергія і реагенти на воду, яку ніхто не отримав", options: { fontSize: 15 } }], { x: 5.9, y: 1.65, w: 6.8, h: 1.2 });
  iconCircle(s, I.money, 4.9, 3.25, 0.8, C.accent3, "apparent losses");
  txt(s, [{ text: "Видимі втрати", options: { bold: true, fontSize: 18, color: C.text2, breakLine: true } },
           { text: "вода спожита, але не оплачена: старі лічильники недообліковують, покази знімають вручну", options: { fontSize: 15 } }], { x: 5.9, y: 3.2, w: 6.8, h: 1.2 });
  iconCircle(s, I.city, 4.9, 4.8, 0.8, C.accent4, "no money");
  txt(s, [{ text: "Немає грошей на модернізацію", options: { bold: true, fontSize: 18, color: C.text2, breakLine: true } },
           { text: "комунальні підприємства з регульованим тарифом не можуть купити систему на сотні мільйонів гривень", options: { fontSize: 15 } }], { x: 5.9, y: 4.75, w: 6.8, h: 1.2 });
  s.addNotes("Оцінки NRW: міжнародні програми IBNET / ЄБРР; у ЄС близько 23 %. Дві складові втрат і відсутність капіталу - причина, чому потрібна модель оплати з економії.");

  // 3. Рішення ------------------------------------------------------------------------------------------
  s = pres.addSlide({ masterName: "Content", sectionTitle: "Вступ" });
  s.addText("Рішення: облік, витоки і аналітика під ключ", { placeholder: "title" });
  const sol = [[I.sensor, "Розумні лічильники NB-IoT", "юрособи, будинкові вузли, приватний сектор; покази щогодини, без обходів"],
               [I.ear, "Акустичні датчики і DMA", "мережа поділена на зони з контролем подачі і тиску; витоки знаходять уночі"],
               [I.grid, "AMI-платформа і аналітика", "водний баланс IWA, ML-класифікація витоків, інтеграція з білінгом"],
               [I.phone, "Застосунок мешканця", "погодинне споживання, сповіщення про протікання, прогноз рахунку, оплата"]];
  sol.forEach(([ic, h, b], i) => {
    const x = 0.6 + i * 3.1;
    card(s, x, 1.6, 2.85, 4.6, "solution card " + (i + 1));
    iconCircle(s, ic, x + 0.95, 1.9, 0.95, C.accent1, "solution " + (i + 1));
    txt(s, h, { x: x + 0.2, y: 3.05, w: 2.45, h: 0.9, fontSize: 17, bold: true, color: C.text2, align: "center", valign: "middle" });
    txt(s, b, { x: x + 0.2, y: 3.95, w: 2.45, h: 2.0, fontSize: 14, align: "left" });
  });
  txt(s, "AquaSense фінансує і встановлює все обладнання; після 10 років воно переходить водоканалу", { x: 0.6, y: 6.35, w: 12.1, h: 0.5, fontSize: 15, italic: true, color: C.accent1 });

  // 4. Бізнес-модель B2B2C -------------------------------------------------------------------------------
  pres.addSection({ title: "Модель" });
  s = pres.addSlide({ masterName: "Content", sectionTitle: "Модель" });
  s.addText("B2B2C: через водоканал до мешканців", { placeholder: "title" });
  const box = (x, y, w, h, t, sub, fill, name) => {
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.1, fill: { color: fill }, line: { color: fill }, objectName: name });
    txt(s, [{ text: t, options: { bold: true, fontSize: 17, color: C.background1, breakLine: true } }, { text: sub, options: { fontSize: 13, color: C.background1 } }],
        { x: x + 0.15, y: y + 0.1, w: w - 0.3, h: h - 0.2, align: "center", valign: "middle" });
  };
  box(0.6, 2.6, 3.0, 1.6, "AquaSense", "обладнання, платформа, дані, фінансування", C.text2, "aquasense box");
  box(5.2, 2.6, 3.0, 1.6, "Водоканал (B2G)", "частка економії + SaaS 6 грн/точку", C.accent1, "utility box");
  box(9.7, 1.3, 3.0, 1.5, "Мешканці (B2B2C)", "лічильник 2 300 грн у розстрочку + 35 грн/міс.", C.accent2, "residents box");
  box(9.7, 3.15, 3.0, 1.3, "Юрособи (B2B)", "преміум-аналітика, субоблік", C.accent4, "b2b box");
  box(9.7, 4.8, 3.0, 1.3, "Партнери з даних", "страховики, міста, водоканали", C.accent3, "data box");
  s.addShape(pres.shapes.LINE, { x: 3.6, y: 3.4, w: 1.6, h: 0, line: { color: H.accent4, width: 2, endArrowType: "triangle", beginArrowType: "triangle" }, objectName: "arrow 1" });
  s.addShape(pres.shapes.LINE, { x: 8.2, y: 3.2, w: 1.5, h: -1.15, line: { color: H.accent4, width: 2, endArrowType: "triangle" }, objectName: "arrow 2" });
  s.addShape(pres.shapes.LINE, { x: 8.2, y: 3.6, w: 1.5, h: 0.2, line: { color: H.accent4, width: 2, endArrowType: "triangle" }, objectName: "arrow 3" });
  s.addShape(pres.shapes.LINE, { x: 2.1, y: 4.2, w: 7.6, h: 1.25, line: { color: H.accent4, width: 1.5, dashType: "dash", endArrowType: "triangle" }, objectName: "arrow 4" });
  txt(s, "Мешканець уже довіряє рахунку водоканалу: AquaSense отримує канал продажу без власної мережі збуту", { x: 0.6, y: 6.35, w: 12.1, h: 0.5, fontSize: 15, italic: true, color: C.accent1 });

  // 5. Shared savings ----------------------------------------------------------------------------------
  s = pres.addSlide({ masterName: "Content", sectionTitle: "Модель" });
  s.addText("Shared savings: оплата лише з результату", { placeholder: "title" });
  s.addChart(pres.charts.BAR, [
    { name: "AquaSense (85 %)", labels: ["Економія пілотного міста, 2030"], values: [184.1] },
    { name: "SaaS-мінімум", labels: ["Економія пілотного міста, 2030"], values: [3.2] },
    { name: "Залишається водоканалу", labels: ["Економія пілотного міста, 2030"], values: [29.3] },
  ], { x: 0.6, y: 1.5, w: 6.4, h: 4.9, barDir: "col", barGrouping: "stacked", chartColors: [H.dk2, H.accent3, H.accent2], showValue: true,
       dataLabelPosition: "ctr", dataLabelColor: "FFFFFF", showLegend: true, legendPos: "b", showTitle: true, title: "Розподіл 216.6 млн грн перевіреної економії (2030), млн грн", valAxisMinVal: 0,
       ...chartText, ...grid() });
  const rowsSS = [["Роки контракту", "AquaSense", "Водоканал"], ["1-4", "85 %", "15 %"], ["5-10", "60 %", "40 %"], ["після 10", "0 %", "100 % + обладнання"]];
  s.addTable(rowsSS.map((r, i) => r.map((c) => ({ text: c, options: { bold: i === 0, color: i === 0 ? C.background1 : C.text1, fill: { color: i === 0 ? C.text2 : (i % 2 ? C.background2 : C.background1) } } }))),
             { x: 7.4, y: 1.6, w: 5.3, colW: [1.8, 1.5, 2.0], fontSize: 14, fontFace: THEME.bodyFontFace, border: { type: "solid", pt: 0.5, color: "DCE6EA" }, rowH: 0.45, objectName: "split table" });
  txt(s, [{ text: "Економія = зменшення реальних втрат x собівартість + повернені видимі втрати x тариф x рівень оплати + менше витрат на покази", options: { breakLine: true } },
           { text: "Верифікація щороку: водний баланс IWA, DMA, незалежний аудитор", options: { breakLine: true } },
           { text: "Межа переговорів: частка 59 % / 42 % дає NPV = 0", options: {} }],
      { x: 7.4, y: 3.85, w: 5.3, h: 2.5, fontSize: 14, paraSpaceAfter: 8 });

  // 6. Ринок і вихід на ринки ----------------------------------------------------------------------------
  s = pres.addSlide({ masterName: "Content", sectionTitle: "Модель" });
  s.addText("Ринок: Україна, далі Молдова і Румунія", { placeholder: "title" });
  s.addChart(pres.charts.BAR, [{ name: "Бал ринку (1-5)", labels: ["Україна", "Румунія", "Молдова", "Грузія", "Сербія", "Польща"], values: [4.3, 3.95, 3.7, 3.3, 3.3, 3.1] }],
             { x: 0.6, y: 1.5, w: 6.2, h: 4.9, barDir: "bar", chartColors: [H.accent1], showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.00",
               showLegend: false, showTitle: true, title: "Пріоритет ринків: потреба, фінансування, регулятор, розмір, бар'єри", valAxisMinVal: 0, valAxisMaxVal: 5, catAxisOrientation: "maxMin", ...chartText, ...grid() });
  const mk = [["2027", "Пілотне місто, 300 тис. мешканців"], ["2029-2031", "Міста 2-4: 210, 150, 250 тис."], ["2030", "Молдова: пілот через програми ЄБРР / ЄІБ"], ["2031", "Румунія: проєкти ЄС для водоканалів"]];
  mk.forEach(([y, t], i) => {
    card(s, 7.2, 1.6 + i * 1.18, 5.5, 1.0, "market step " + (i + 1));
    txt(s, y, { x: 7.4, y: 1.7 + i * 1.18, w: 1.4, h: 0.8, fontSize: 18, bold: true, color: C.accent1, valign: "middle" });
    txt(s, t, { x: 8.8, y: 1.7 + i * 1.18, w: 3.8, h: 0.8, fontSize: 14, valign: "middle" });
  });

  // 7. Тракція / North Star -----------------------------------------------------------------------------
  pres.addSection({ title: "Зростання" });
  s = pres.addSlide({ masterName: "Content", sectionTitle: "Зростання" });
  s.addText("North Star: перевірена економія води", { placeholder: "title" });
  s.addChart(pres.charts.BAR, [{ name: "тис. м3 / міс.", labels: D.nsm.map((q) => q[0]), values: D.nsm.map((q) => q[1]) }],
             { x: 0.6, y: 1.5, w: 8.2, h: 4.9, barDir: "col", chartColors: [H.accent2], showValue: true, dataLabelPosition: "outEnd", showLegend: false,
               showTitle: true, title: "Ціль за кварталами, тис. м3 на місяць (усі міста)", ...chartText, ...grid() });
  stat(s, 9.2, 1.7, 3.5, "42 -> 26 %", "NRW пілотного міста", "nrw", C.accent1, 32);
  stat(s, 9.2, 3.3, 3.5, "71 %", "доходу рахується з North Star", "share");
  stat(s, 9.2, 4.9, 3.5, "~1 квартал", "North Star випереджає дохід (верифікація перед оплатою)", "lead", C.text2, 32);

  // 8. Продукти даних ----------------------------------------------------------------------------------
  s = pres.addSlide({ masterName: "Content", sectionTitle: "Зростання" });
  s.addText("Дані: три продукти, маржа 87 %", { placeholder: "title" });
  const dp = [[I.shield, "AquaRisk Score API", "страховикам і керуючим компаніям: бал ризику залиття будинку", "5.1 млн грн"],
              [I.chart, "Network Intelligence", "водоканалам і МФО: бенчмарки NRW, ILI, замовні дослідження", "8.3 млн грн"],
              [I.city, "Urban Demand Insights", "містам, девелоперам, університетам: агрегований попит районів", "5.5 млн грн"]];
  dp.forEach(([ic, h, b, v], i) => {
    const x = 0.6 + i * 4.1;
    card(s, x, 1.55, 3.8, 3.7, "data product " + (i + 1));
    iconCircle(s, ic, x + 0.3, 1.8, 0.8, C.accent1, "data icon " + (i + 1));
    txt(s, h, { x: x + 1.25, y: 1.8, w: 2.45, h: 0.8, fontSize: 17, bold: true, color: C.text2, valign: "middle" });
    txt(s, b, { x: x + 0.3, y: 2.8, w: 3.2, h: 1.4, fontSize: 14 });
    txt(s, v + " за 24 міс.", { x: x + 0.3, y: 4.35, w: 3.2, h: 0.6, fontSize: 18, bold: true, color: C.accent1 });
  });
  stat(s, 0.6, 5.45, 3.2, "18.8 млн грн", "дохід 2028-2029", "data rev", C.accent1, 28);
  stat(s, 4.0, 5.45, 3.0, "44 %", "ROI продуктів даних", "data roi");
  txt(s, "Погодинні дані квартир не продаються: лише агрегати k >= 10 або бал будинку зі згодою полісника; DPIA, DPO, opt-out за 24 год",
      { x: 7.4, y: 5.5, w: 5.3, h: 1.2, fontSize: 14, italic: true, color: C.accent4 });

  // 9. AARRR -------------------------------------------------------------------------------------------
  s = pres.addSlide({ masterName: "Content", sectionTitle: "Зростання" });
  s.addText("Залучення мешканців: LTV:CAC 12.8x", { placeholder: "title" });
  const ch = [["Рахунок + QR", 45], ["Реферали", 70], ["Страховики", 110], ["Контент", 150], ["ОСББ", 160], ["Монтажники", 220], ["Соцмережі", 260]];
  s.addChart(pres.charts.BAR, [{ name: "CAC, грн", labels: ch.map((c) => c[0]), values: ch.map((c) => c[1]) }],
             { x: 0.6, y: 1.5, w: 7.0, h: 4.9, barDir: "bar", chartColors: [H.accent1], showValue: true, dataLabelPosition: "outEnd", showLegend: false,
               showTitle: true, title: "CAC за каналами, грн (змішаний 109 грн)", catAxisOrientation: "maxMin", ...chartText, ...grid() });
  stat(s, 8.1, 1.6, 4.6, `${fmt(D.aarrr.ltv_sub)} грн`, "LTV підписника після податку (відтік 1.2 %/міс.)", "ltv");
  stat(s, 8.1, 3.15, 4.6, "5.3 міс.", "окупність CAC", "payback");
  stat(s, 8.1, 4.7, 4.6, "9 хв", "від QR до першого графіка і «нічної перевірки» (ціль < 15 хв)", "ttv", C.text2);

  // 10. Конкуренти -------------------------------------------------------------------------------------
  s = pres.addSlide({ masterName: "Content", sectionTitle: "Зростання" });
  s.addText("Чим ми відрізняємось", { placeholder: "title" });
  const comp = [["", "Виробники лічильників", "Інтегратори (донорські кошти)", "NRW-аналітика (ПЗ)", "AquaSense"],
                ["Capex водоканалу", "так", "грант або так", "окремо", "0"],
                ["Оплата за результат", "ні", "ні", "частково", "так"],
                ["Обладнання + ПЗ + дані", "обладнання", "проєкт", "лише ПЗ", "усе разом"],
                ["Сервіс мешканцям", "ні", "ні", "ні", "застосунок, підписка"],
                ["Незалежність від виробника", "ні", "так", "так", "так"]];
  s.addTable(comp.map((r, i) => r.map((c, j) => ({ text: c, options: { bold: i === 0 || j === 0 || j === 4, color: i === 0 ? C.background1 : (j === 4 ? C.accent1 : C.text1),
                                                                     fill: { color: i === 0 ? C.text2 : (j === 4 ? C.background2 : C.background1) } } }))),
             { x: 0.6, y: 1.55, w: 12.1, colW: [2.9, 2.3, 2.5, 2.1, 2.3], fontSize: 14, fontFace: THEME.bodyFontFace, rowH: 0.62, border: { type: "solid", pt: 0.5, color: "DCE6EA" }, objectName: "competitors" });
  txt(s, "Реакція конкурентів: великі виробники - партнери, а не суперники (ми купуємо їхнє обладнання); для профінансованих донорами проєктів - режим «лише SaaS + гарантія результату»",
      { x: 0.6, y: 5.6, w: 12.1, h: 0.9, fontSize: 14, italic: true, color: C.accent4 });

  // 11. Екосистема ------------------------------------------------------------------------------------
  s = pres.addSlide({ masterName: "Content", sectionTitle: "Зростання" });
  s.addText("Партнерська екосистема", { placeholder: "title" });
  const eco = [[I.sensor, "Технологічні", "Kamstrup, Diehl Metering, Apator, Axioma, Gutermann, Київстар, lifecell, Esri"],
               [I.people, "Дистрибуція", "монтажні компанії і повірочні лабораторії, об'єднання ОСББ, керуючі компанії (15 % revenue share)"],
               [I.money, "Стратегічні", "ARX, UNIQA, ІНГО (знижка полісникам), ЄБРР, ЄІБ, NEFCO, асоціація «Укрводоканалекологія», АМУ"],
               [I.chart, "Developer / дослідження", "проптех і платформи будинків (API), КПІ ім. Сікорського, Львівська політехніка"]];
  eco.forEach(([ic, h, b], i) => {
    const x = 0.6 + (i % 2) * 6.15, y = 1.6 + Math.floor(i / 2) * 2.55;
    card(s, x, y, 5.95, 2.3, "eco card " + (i + 1));
    iconCircle(s, ic, x + 0.3, y + 0.3, 0.85, C.accent1, "eco icon " + (i + 1));
    txt(s, h, { x: x + 1.4, y: y + 0.3, w: 4.3, h: 0.6, fontSize: 18, bold: true, color: C.text2, valign: "middle" });
    txt(s, b, { x: x + 1.4, y: y + 0.95, w: 4.35, h: 1.2, fontSize: 14 });
  });

  // 12. Метрики -----------------------------------------------------------------------------------------
  s = pres.addSlide({ masterName: "Content", sectionTitle: "Зростання" });
  s.addText("Керуємо через 30 метрик у 3 рівнях", { placeholder: "title" });
  const lv = [["L1", "North Star", "перевірена економія води, тис. м3/міс.", C.text2],
              ["L2", "12 KPI", "ARR, NRW клієнтів, відтік, NRR, NPS, CAC, LTV:CAC, доступність даних, activation, runway, Rule of 40, частка даних", C.accent1],
              ["L3", "17 операційних", "витоки на 100 км, час до ремонту, хибні спрацювання, монтаж за планом, DAU/MAU, звернення, pipeline, win rate", C.accent4]];
  lv.forEach(([l, h, b, col], i) => {
    const y = 1.6 + i * 1.6, x = 0.6 + i * 0.6;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: 12.1 - i * 1.2, h: 1.35, rectRadius: 0.1, fill: { color: col }, line: { color: col }, objectName: "level " + l });
    txt(s, l + " · " + h, { x: x + 0.3, y: y + 0.15, w: 3.4, h: 1.05, fontSize: 20, bold: true, color: C.background1, valign: "middle" });
    txt(s, b, { x: x + 3.7, y: y + 0.15, w: 8.0 - i * 1.2, h: 1.05, fontSize: 14, color: C.background1, valign: "middle" });
  });
  txt(s, "4 дашборди: Executive, Product, Sales, Customer Success; кожна метрика має формулу, джерело, власника і пороги червоний / жовтий / зелений",
      { x: 0.6, y: 6.4, w: 12.1, h: 0.5, fontSize: 14, italic: true, color: C.accent4 });

  // 13. Фінанси -------------------------------------------------------------------------------------------
  pres.addSection({ title: "Фінанси" });
  s = pres.addSlide({ masterName: "Content", sectionTitle: "Фінанси" });
  s.addText("Фінанси: NPV 332 млн грн, IRR 30.5 %", { placeholder: "title" });
  const yrs = YEARS.slice(0, 10);
  const groups = { "Shared savings": ["Shared savings (частка економії)"], "Software": ["Software: SaaS AMI/MDM для водоканалів", "Software: преміум-аналітика B2B", "Software: підписка мешканців (B2B2C)"],
                   "Hardware": ["Hardware: квартирні лічильники в розстрочку (B2B2C)", "Hardware: продаж субобліку B2B"], "Data": ["Data: знеособлена аналітика"] };
  s.addChart(pres.charts.BAR, Object.entries(groups).map(([n, keys]) => ({ name: n, labels: yrs, values: yrs.map((_, i) => Math.round(keys.reduce((a, k) => a + P1[k][i], 0))) })),
             { x: 0.6, y: 1.5, w: 8.2, h: 4.9, barDir: "col", barGrouping: "stacked", chartColors: [H.dk2, H.accent1, H.accent2, H.accent3], showLegend: true, legendPos: "b",
               showTitle: true, title: "Дохід за потоками, млн грн", ...chartText, ...grid() });
  stat(s, 9.2, 1.6, 3.5, "7.5 млрд грн", "дохід 2027-2040", "rev", C.accent1, 28);
  stat(s, 9.2, 3.15, 3.5, "1.9 млрд грн", "capex, 70 % - проєктний борг SPV", "capex2", C.accent1, 28);
  stat(s, 9.2, 4.7, 3.5, "2034", "окупність; пікова потреба 480 млн грн", "payback2", C.text2);

  // 14. Cash flow --------------------------------------------------------------------------------------
  s = pres.addSlide({ masterName: "Content", sectionTitle: "Фінанси" });
  s.addText("Cash flow: інвестиційна фаза до 2031 р.", { placeholder: "title" });
  s.addChart(pres.charts.LINE, [{ name: "Накопичений FCF", labels: yrs, values: P1["Накопичений FCF"].slice(0, 10).map((v) => Math.round(v)) },
                                { name: `Лише пілотне місто (NPV +${PILOT.npv} млн грн)`, labels: yrs, values: PILOT.cum_fcf.slice(0, 10).map((v) => Math.round(v)) }],
             { x: 0.6, y: 1.5, w: 8.2, h: 4.9, chartColors: [H.accent1, H.accent3], lineSize: 3, lineDataSymbol: "circle", lineDataSymbolSize: 7, showLegend: true, legendPos: "b",
               showTitle: true, title: "Накопичений вільний грошовий потік, млн грн", ...chartText, ...grid() });
  txt(s, [{ text: "Дві структури фінансування", options: { bold: true, fontSize: 18, color: C.text2, breakLine: true } },
           { text: "OpCo (платформа, команда, продажі) - венчурний капітал", options: { bullet: true, breakLine: true } },
           { text: "SPV на місто (обладнання + права вимоги за контрактом) - 30 % капіталу, 70 % кредиту ЄБРР / NEFCO / банків", options: { bullet: true, breakLine: true } },
           { text: "Мінімальний залишок коштів - 7.1 млн грн (травень 2028, момент bridge)", options: { bullet: true } }],
      { x: 9.1, y: 1.6, w: 3.6, h: 4.8, fontSize: 14, paraSpaceAfter: 10 });
  s.addNotes("Ряд «лише пілотне місто» - сценарій частини 1 з одним містом. Навіть один пілот дає NPV > 0, тож ризик затримки Series A контрольований.");

  // 15. Раунд ---------------------------------------------------------------------------------------------
  s = pres.addSlide({ masterName: "Content", sectionTitle: "Фінанси" });
  s.addText("Series A: $4.5 млн на міста 2-4", { placeholder: "title" });
  s.addChart(pres.charts.DOUGHNUT, [{ name: "Використання коштів", labels: ["Команди міст", "Капітал SPV (30 %)", "Продажі і міжнародний пілот", "Продукти даних", "Резерв"], values: [40, 30, 15, 10, 5] }],
             { x: 0.6, y: 1.5, w: 6.0, h: 4.9, holeSize: 55, chartColors: [H.dk2, H.accent1, H.accent2, H.accent3, H.accent4], showPercent: true, showLegend: true, legendPos: "r",
               dataLabelColor: "FFFFFF", showTitle: true, title: "Використання коштів Series A", ...chartText });
  const rounds = [["Pre-seed", "09.2026", "$0.3 млн"], ["Seed", "01.2027", "$2.0 млн"], ["Bridge (SAFE)", "06.2028", "$1.0 млн"], ["Series A", "03.2029", "$4.5 млн"]];
  s.addTable([["Раунд", "Коли", "Сума"], ...rounds].map((r, i) => r.map((c) => ({ text: c, options: { bold: i === 0 || i === 4, color: i === 0 ? C.background1 : C.text1, fill: { color: i === 0 ? C.text2 : (i === 4 ? C.background2 : C.background1) } } }))),
             { x: 7.0, y: 1.6, w: 5.7, colW: [2.2, 1.7, 1.8], fontSize: 14, fontFace: THEME.bodyFontFace, rowH: 0.45, border: { type: "solid", pt: 0.5, color: "DCE6EA" }, objectName: "rounds" });
  stat(s, 7.0, 4.15, 2.7, `$${D.valuation.series_a.pre_money_usd} млн`, "pre-money", "pre");
  stat(s, 9.9, 4.15, 2.8, `${(D.valuation.series_a.dilution * 100).toFixed(1)} %`, "частка інвестора", "dil", C.text2);
  txt(s, "Віхи до раунду: ARR > 110 млн грн, NRW пілоту < 36 %, договір з містом 2", { x: 7.0, y: 5.85, w: 5.7, h: 0.6, fontSize: 14, italic: true, color: C.accent4 });

  // 16. Оцінка ----------------------------------------------------------------------------------------
  s = pres.addSlide({ masterName: "Content", sectionTitle: "Фінанси" });
  s.addText("Оцінка у 2033 р.: $45-90 млн", { placeholder: "title" });
  const v = D.valuation.exit_2033;
  const fx = D.valuation.fx_2033;
  const keys = ["низький", "середній", "високий"];
  s.addChart(pres.charts.BAR, [
    { name: "DCF", labels: ["Низький", "Середній", "Високий"], values: keys.map((k) => Math.round(v[k].dcf / fx)) },
    { name: "Revenue multiple", labels: ["Низький", "Середній", "Високий"], values: keys.map((k) => Math.round(v[k].rev_mult / fx)) },
    { name: "EV/EBITDA", labels: ["Низький", "Середній", "Високий"], values: keys.map((k) => Math.round(v[k].ebitda_mult / fx)) },
  ], { x: 0.6, y: 1.5, w: 7.8, h: 4.9, barDir: "col", barGrouping: "clustered", chartColors: [H.dk2, H.accent1, H.accent2], showValue: true, dataLabelPosition: "outEnd",
       showLegend: true, legendPos: "b", showTitle: true, title: "Оцінка трьома методами, $ млн", ...chartText, ...grid() });
  stat(s, 8.8, 1.6, 3.9, `$${Math.round(v["середній"].usd)} млн`, "середня оцінка (середнє трьох методів)", "mid");
  txt(s, [{ text: "Порівняльні компанії: Itron, Badger Meter, Xylem (Sensus), Landis+Gyr; EV/Revenue 1-8x", options: { bullet: true, breakLine: true } },
           { text: "Знижка за масштаб і ризик України, премія за контрактний дохід на 10 років", options: { bullet: true, breakLine: true } },
           { text: "DCF - найнадійніший: EV/EBITDA завищує через великий capex", options: { bullet: true } }],
      { x: 8.8, y: 3.35, w: 3.9, h: 3.0, fontSize: 14, paraSpaceAfter: 8 });

  // 17. Команда -----------------------------------------------------------------------------------------
  s = pres.addSlide({ masterName: "Content", sectionTitle: "Фінанси" });
  s.addText("Команда: 5 -> 28 осіб за 24 місяці", { placeholder: "title" });
  s.addChart(pres.charts.BAR, [
    { name: "12.2027", labels: ["Керівництво", "Продукт і розробка", "Дані і ML", "Впровадження", "Продажі", "Підтримка і безпека"], values: [3, 7, 2, 6, 3, 3] },
    { name: "12.2028", labels: ["Керівництво", "Продукт і розробка", "Дані і ML", "Впровадження", "Продажі", "Підтримка і безпека"], values: [3, 8, 4, 6, 3, 4] },
  ], { x: 0.6, y: 1.5, w: 7.4, h: 4.9, barDir: "bar", barGrouping: "clustered", chartColors: [H.accent2, H.dk2], showValue: true, dataLabelPosition: "outEnd",
       showLegend: true, legendPos: "b", showTitle: true, title: "Осіб за відділами", catAxisOrientation: "maxMin", ...chartText, ...grid() });
  txt(s, [{ text: "Ключові ролі", options: { bold: true, fontSize: 18, color: C.text2, breakLine: true } },
           { text: "CEO і CTO - засновники (IoT, водні мережі)", options: { bullet: true, breakLine: true } },
           { text: "CFO з досвідом проєктного фінансування МФО", options: { bullet: true, breakLine: true } },
           { text: "Інженери DMA і акустики, інтегратор білінгу", options: { bullet: true, breakLine: true } },
           { text: "Data scientists: витоки, ризик протікань", options: { bullet: true, breakLine: true } },
           { text: "Далі - «команда міста» на кожне нове місто", options: { bullet: true } }],
      { x: 8.4, y: 1.6, w: 4.3, h: 4.8, fontSize: 14, paraSpaceAfter: 8 });

  // 18. Ризики і вихід (темний) -------------------------------------------------------------------------
  s = pres.addSlide({ masterName: "Dark title", sectionTitle: "Фінанси" });
  s.addText("Ризики під контролем, вихід - стратегічний продаж", { placeholder: "title" });
  s.addText("Xylem, Itron, Kamstrup, Diehl, Badger Meter, Veolia · 2033-2035 · запасний шлях - портфель SPV інфраструктурному фонду", { placeholder: "body" });
  const rk = [["Видимі втрати нижче плану", "пілот з go / no-go"], ["Регулятор і тариф", "інвестпрограма до старту"], ["Довіра до даних", "лише агрегати, окремі згоди"], ["Затримка раунду", "bridge, NPV > 0 і для одного міста"]];
  rk.forEach(([r, m], i) => {
    const x = 0.8 + i * 3.0;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 5.4, w: 2.8, h: 1.4, rectRadius: 0.1, fill: { color: C.accent1 }, line: { color: C.accent1 }, objectName: "risk " + (i + 1) });
    txt(s, [{ text: r, options: { bold: true, fontSize: 14, color: C.background1, breakLine: true } }, { text: m, options: { fontSize: 13, color: C.background1 } }],
        { x: x + 0.15, y: 5.5, w: 2.5, h: 1.2, valign: "middle" });
  });
  iconCircle(s, I.flag, 0.8, 0.9, 1.1, C.accent1, "exit");

  const out = path.join(__dirname, "AquaSense_pitch_deck.pptx");
  await pres.writeFile({ fileName: out });
  await applyTheme(out, THEME);
  console.log("saved", out);
})();
