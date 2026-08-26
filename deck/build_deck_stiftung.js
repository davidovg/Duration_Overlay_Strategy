// Duration Overlay — Präsentation im Stiftungs-CI (weiß / Petrol / Tan, Arial)
// Korrigierte 2026-Story: Sensor-Freeze, TREND-Modus seit April, Score −0,04, BERP10-Benchmark
const pptxgen = require("pptxgenjs");
const fs = require("fs");

const PETROL = "002E3C", TAN = "AF9673", TEAL = "3A7E8A", RUST = "9B5C2F",
      SAGE = "93C1B4", MUT = "5C6B70", LINE = "E3DED6", BGT = "F4F6F5";
const CI = "assets/ci";
const F = "Arial";

const p = new pptxgen();
p.layout = "LAYOUT_WIDE"; // 13.33 x 7.5

function base(s, title, kicker) {
  s.background = { color: "FFFFFF" };
  if (title) s.addText(title, { x: 0.55, y: 0.42, w: 11.4, h: 0.75, fontFace: F, fontSize: 26, color: PETROL, bold: true, margin: 0 });
  s.addImage({ path: "assets/logo_corner.png", x: 12.35, y: 0.28, w: 0.48, h: 0.41 });
  s.addText("Stand: 14.08.2026  ·  Quelle: Refinitiv, Bloomberg, eigene Berechnungen  ·  Ausschließlich zu Informationszwecken; kein Angebot. Historische Wertentwicklungen sind kein verlässlicher Indikator für zukünftige Ergebnisse.",
    { x: 0.55, y: 7.15, w: 12.3, h: 0.25, fontFace: F, fontSize: 7, color: MUT, margin: 0 });
}
function card(s, x, y, w, h, fill) {
  s.addShape("rect", { x, y, w, h, fill: { color: fill || BGT }, line: { color: LINE, width: 0.75 } });
}
function stat(s, x, y, w, big, label, col) {
  card(s, x, y, w, 1.35);
  s.addText(big, { x: x + 0.12, y: y + 0.12, w: w - 0.24, h: 0.72, fontFace: F, fontSize: 30, bold: true, color: col || PETROL, margin: 0 });
  s.addText(label, { x: x + 0.12, y: y + 0.82, w: w - 0.24, h: 0.45, fontFace: F, fontSize: 10.5, color: MUT, margin: 0 });
}

// ---------- 1 · Titel (Original-Layout: weiß, Logo zentriert) ----------
let s = p.addSlide();
s.background = { color: "FFFFFF" };
s.addText("Ausschließlich zu Marketing- und Informationszwecken.",
  { x: 0.45, y: 0.5, w: 5.5, h: 0.3, fontFace: F, fontSize: 10, bold: true, color: PETROL, margin: 0 });
s.addImage({ path: "assets/logo_title.png", x: 5.92, y: 0.5, w: 1.5, h: 1.0 });
s.addText("Duration Overlay", { x: 0.7, y: 2.85, w: 11.9, h: 1.0, fontFace: F, fontSize: 46, color: PETROL, bold: true, align: "center", margin: 0 });
s.addText("Topologie misst das Risiko. Makro gibt die Richtung.",
  { x: 0.7, y: 3.9, w: 11.9, h: 0.5, fontFace: F, fontSize: 21, bold: true, color: "1C2B30", align: "center", margin: 0 });
s.addShape("rect", { x: 5.92, y: 4.62, w: 1.5, h: 0.09, fill: { color: TAN } });
s.addText("Systematische Duration-Steuerung im Euro-Bund-Future · fünf Faktoren · Mandat ±20 Jahre",
  { x: 0.7, y: 4.95, w: 11.9, h: 0.4, fontFace: F, fontSize: 13.5, color: MUT, align: "center", margin: 0 });
s.addText("Boyan Davidov  ·  Update Montag, 17. August 2026 (Daten per Freitagsschluss 14.08.2026)",
  { x: 0.7, y: 5.5, w: 11.9, h: 0.4, fontFace: F, fontSize: 13.5, bold: true, color: PETROL, align: "center", margin: 0 });
s.addNotes("Begrüßung. Ein Satz: Wir steuern die Duration des Portfolios systematisch, mit fünf Faktoren, im Rahmen von plus/minus 20 Jahren. Heute: Methodik, aktuelles Signal und Performance seit Jahresbeginn gegen die Benchmark BERP10.");

// ---------- 2 · Idee & Mandat ----------
s = p.addSlide();
base(s, "Die Idee in einem Satz", "Überblick");
s.addText([
  { text: "Wir messen jede Woche, wie ", options: {} },
  { text: "ruhig oder nervös", options: { bold: true, color: TEAL } },
  { text: " die Märkte verbunden sind — und stellen danach ein, ", options: {} },
  { text: "wie viel Zinsrisiko", options: { bold: true, color: TEAL } },
  { text: " wir im Euro-Bund-Future halten.", options: {} },
], { x: 0.55, y: 1.55, w: 12.2, h: 0.9, fontFace: F, fontSize: 19, color: "1C2B30", margin: 0 });
stat(s, 0.55, 2.75, 2.9, "±20 J", "Mandat: Duration-Spielraum");
stat(s, 3.65, 2.75, 2.9, "5", "Faktoren, gleichgewichtet");
stat(s, 6.75, 2.75, 2.9, "0,61", "Sharpe seit 2007 (nach Kosten)", TEAL);
stat(s, 9.85, 2.75, 2.9, "1 Woche", "Rhythmus, Freitagsschluss");
card(s, 0.55, 4.45, 6.0, 2.35);
s.addText("Was das Programm NICHT ist", { x: 0.75, y: 4.65, w: 5.6, h: 0.3, fontFace: F, fontSize: 13, bold: true, color: PETROL, margin: 0 });
s.addText([
  { text: "Keine Zinsprognose — wir sagen nicht, wo die Rendite in 12 Monaten steht.", options: { bullet: true, breakLine: true } },
  { text: "Kein Hebel-Produkt — der Score ist auf ±1 begrenzt, die Position auf ±20 Jahre.", options: { bullet: true, breakLine: true } },
  { text: "Keine Blackbox — jeder Faktor ist eine nachrechenbare Formel.", options: { bullet: true } },
], { x: 0.75, y: 5.0, w: 5.6, h: 1.7, fontFace: F, fontSize: 12, color: "333333", paraSpaceAfter: 8, margin: 0 });
card(s, 6.8, 4.45, 5.95, 2.35);
s.addText("Wie eine Woche abläuft", { x: 7.0, y: 4.65, w: 5.5, h: 0.3, fontFace: F, fontSize: 13, bold: true, color: PETROL, margin: 0 });
s.addText([
  { text: "Freitag: Schlusskurse von 23 Märkten einsammeln.", options: { bullet: true, breakLine: true } },
  { text: "Wochenende: Netzwerk + 5 Faktoren rechnen → ein Score zwischen −1 und +1.", options: { bullet: true, breakLine: true } },
  { text: "Montag: Score × 20 Jahre = Zielposition; Umsetzung im Bund-Future.", options: { bullet: true } },
], { x: 7.0, y: 5.0, w: 5.5, h: 1.7, fontFace: F, fontSize: 12, color: "333333", paraSpaceAfter: 8, margin: 0 });
s.addNotes("Kernbotschaft: Wir messen Marktstruktur, nicht Meinung. Sharpe 0,61 seit 2007 nach Kosten, Bund long-only im selben Zeitraum 0,11. Der Rhythmus ist wöchentlich, mit einer Woche Ausführungsverzögerung im Backtest — konservativ gerechnet.");

// ---------- 3 · Schema 5 Schritte ----------
s = p.addSlide();
base(s, "Vom Kurs zum Score — fünf Schritte", "Schema");
const steps = [
  ["1", "Radius messen", "Gravitationsradius der 8 EUR-Kreuzkurse: Wie weit schwingen die Währungen auseinander? Kleiner Radius = ruhige See."],
  ["2", "Wald bauen", "Korrelationsnetz aus 23 Märkten (126 Tage, |ρ| ≥ 0,3). Kennzahlen: Dichte, Grad-Kennzahl κ, Riesencluster S."],
  ["3", "Faktoren rechnen", "LG (strukturell long), TS (Topologie-Schalter), REV (Gegenbewegung), FUEL (Makro), RV (Spread-Bücher) — je −1 bis +1."],
  ["4", "Mitteln & bremsen", "Score = Durchschnitt der 5 Faktoren. FIRE-Bremse: Bei Ansteckungsgefahr (κ > 2, wachsender Riesencluster) wird LG um 25 % gekürzt."],
  ["5", "Umsetzen", "Score × 20 Jahre = Duration-Position im Euro-Bund-Future. Ausführung eine Woche später, 1 bp Kosten je Umschichtung."],
];
steps.forEach((st, i) => {
  const x = 0.55 + i * 2.51;
  card(s, x, 1.8, 2.31, 4.4, "FFFFFF");
  s.addShape("ellipse", { x: x + 0.16, y: 2.0, w: 0.52, h: 0.52, fill: { color: i === 4 ? TAN : PETROL } });
  s.addText(st[0], { x: x + 0.16, y: 2.0, w: 0.52, h: 0.52, fontFace: F, fontSize: 18, bold: true, color: "FFFFFF", align: "center", valign: "middle", margin: 0 });
  s.addText(st[1], { x: x + 0.16, y: 2.7, w: 2.0, h: 0.55, fontFace: F, fontSize: 13.5, bold: true, color: PETROL, margin: 0 });
  s.addText(st[2], { x: x + 0.16, y: 3.3, w: 2.0, h: 2.7, fontFace: F, fontSize: 10.5, color: "3d4a4f", margin: 0 });
  if (i < 4) s.addText("→", { x: x + 2.28, y: 3.6, w: 0.3, h: 0.4, fontFace: F, fontSize: 16, color: TAN, bold: true, align: "center", margin: 0 });
});
s.addNotes("Reihenfolge betonen: erst Geometrie (Radius), dann Topologie (Wald), dann erst Signale. Die FIRE-Bremse greift nur in Schritt 4 und nur auf den Long-Faktor LG — deshalb kostet sie im Backtest keine Sharpe (0,61 mit wie ohne).");

// ---------- 4 · Radius ----------
s = p.addSlide();
base(s, "Schritt 1 · Der Gravitationsradius", "Geometrie");
s.addImage({ path: `${CI}/radius.png`, x: 0.55, y: 1.7, w: 7.3, h: 2.5 });
s.addImage({ path: `${CI}/radius_quintile.png`, x: 0.55, y: 4.35, w: 5.0, h: 2.6 });
card(s, 8.1, 1.7, 4.65, 2.5);
s.addText("Das Währungsdreieck", { x: 8.3, y: 1.9, w: 4.25, h: 0.3, fontFace: F, fontSize: 13, bold: true, color: PETROL, margin: 0 });
s.addText("Zwei Währungspaare bilden mit dem Kreuzkurs ein Dreieck: Die Seiten sind die Volatilitäten, der Winkel ist die Korrelation (cos θ = ρ). Der Radius ist der Abstand zum Schwerpunkt — je größer, desto weiter „fliegen“ die Währungen auseinander. Wir mitteln über alle 28 Paare der 8 EUR-Kreuzkurse.",
  { x: 8.3, y: 2.25, w: 4.25, h: 1.85, fontFace: F, fontSize: 11, color: "3d4a4f", margin: 0 });
card(s, 5.75, 4.35, 7.0, 2.6);
s.addText("Warum uns das interessiert", { x: 5.95, y: 4.55, w: 6.6, h: 0.3, fontFace: F, fontSize: 13, bold: true, color: PETROL, margin: 0 });
s.addText([
  { text: "Der Radius läuft dem Bund-Risiko voraus: Im obersten Quintil ist die Bund-Volatilität der nächsten 4 Wochen ~55 % höher als im untersten (6,8 vs. 4,4 % p.a.).", options: { bullet: true, breakLine: true } },
  { text: "Kleiner Radius → wir können uns die strukturelle Long-Prämie leisten (Faktor LG hoch).", options: { bullet: true, breakLine: true } },
  { text: "Realisierte Version; Korrelation 0,90 zur impliziten (Optionspreise).", options: { bullet: true } },
], { x: 5.95, y: 4.9, w: 6.6, h: 1.9, fontFace: F, fontSize: 11.5, color: "3d4a4f", paraSpaceAfter: 7, margin: 0 });
s.addNotes("Anschaulich: Das Dreieck kommt aus dem Kosinussatz — Vol der beiden Beine, Kreuz-Vol als dritte Seite. Der Radius ist ein Drittel der Wurzel aus σi² + σj² + 2ρσiσj. Frage nach Konstantinov/Fabozzi: Ja, das ist deren FX-Gravity-Konzept, realisiert statt implizit gerechnet.");

// ---------- 5 · Wald / Netzwerk ----------
s = p.addSlide();
base(s, "Schritt 2 · Der Korrelations-Wald", "Topologie");
const nodesTxt = [
  ["Anleihen (7)", "DE 2/10/30 J · US, IT, FR, ES 10 J"],
  ["Währungen (8)", "EUR gegen USD, JPY, GBP, CHF, SEK, NOK, AUD, CAD"],
  ["Aktien (3)", "S&P 500, DAX, EuroStoxx 50"],
  ["Volatilität (2)", "VIX, V2X"],
];
card(s, 0.55, 1.7, 5.6, 2.9);
s.addText("Das Universum: 23 Märkte", { x: 0.75, y: 1.9, w: 5.2, h: 0.3, fontFace: F, fontSize: 13, bold: true, color: PETROL, margin: 0 });
nodesTxt.forEach((r, i) => {
  s.addText(r[0], { x: 0.75, y: 2.35 + i * 0.55, w: 1.9, h: 0.45, fontFace: F, fontSize: 11.5, bold: true, color: TEAL, margin: 0 });
  s.addText(r[1], { x: 2.7, y: 2.35 + i * 0.55, w: 3.3, h: 0.45, fontFace: F, fontSize: 10.5, color: "3d4a4f", margin: 0 });
});
card(s, 6.4, 1.7, 6.35, 2.9);
s.addText("Drei Kennzahlen pro Woche", { x: 6.6, y: 1.9, w: 6.0, h: 0.3, fontFace: F, fontSize: 13, bold: true, color: PETROL, margin: 0 });
s.addText([
  { text: "Dichte — Anteil der aktiven Kanten (|ρ| ≥ 0,3) an allen möglichen. Aktuell z-Score +2,7: ungewöhnlich dichtes Netz.", options: { bullet: true, breakLine: true } },
  { text: "κ (Kappa) — ⟨k²⟩/⟨k⟩, die Molloy-Reed-Kennzahl. κ > 2: Eine Störung kann sich über das Netz ausbreiten („der Wald ist trocken“).", options: { bullet: true, breakLine: true } },
  { text: "S — Größe des Riesenclusters (Anteil verbundener Knoten). Wächst S über seinen Median, herrscht Ansteckungsgefahr.", options: { bullet: true } },
], { x: 6.6, y: 2.25, w: 6.0, h: 2.2, fontFace: F, fontSize: 11.5, color: "3d4a4f", paraSpaceAfter: 8, margin: 0 });
card(s, 0.55, 4.85, 12.2, 1.95, "FFFFFF");
s.addText("Gegen Scheinkorrelation", { x: 0.75, y: 5.05, w: 11.8, h: 0.3, fontFace: F, fontSize: 13, bold: true, color: PETROL, margin: 0 });
s.addText([
  { text: "Schwelle |ρ| ≥ 0,3 über 126 Handelstage: Zufallskorrelationen dieser Größe sind bei n = 126 statistisch selten (p < 0,1 %).", options: { bullet: true, breakLine: true } },
  { text: "Wir handeln nie eine einzelne Kante, sondern nur aggregierte Kennzahlen des ganzen Netzes — einzelne Ausreißer verwässern.", options: { bullet: true, breakLine: true } },
  { text: "Renditen (Differenzen/Log-Returns), keine Kurs-Niveaus — kein gemeinsamer Trend als Scheintreiber.", options: { bullet: true } },
], { x: 0.75, y: 5.4, w: 11.8, h: 1.35, fontFace: F, fontSize: 11, color: "3d4a4f", paraSpaceAfter: 6, margin: 0 });
s.addNotes("„Wald trocken“ = κ über 2: Im Perkolationsbild genügt dann ein Funke, damit ein Feuer das Netz erfasst. Dichte misst, WIE VIEL verbunden ist; κ misst, WIE die Verbindungen verteilt sind — ein Netz kann dicht sein, ohne ansteckend zu sein, und umgekehrt.");

// ---------- 6 · Die 5 Faktoren ----------
s = p.addSlide();
base(s, "Schritt 3 · Die fünf Faktoren", "Signale");
const fac = [
  ["LG", "strukturell long", "Ruhige See = Long-Prämie kassieren. Aus Radius (Geometrie) und Dichte (Topologie): je ruhiger, desto näher an +1. Nie negativ.", TEAL],
  ["TS", "Topologie-Schalter", "Dichtes Netz (z > 0): Trendfolge auf den Bund (3 Trend-Messungen). Lockeres Netz: halb Carry, halb Gegenbewegung.", PETROL],
  ["REV", "Gegenbewegung", "Lehnt sich gegen die 4-Wochen-Bewegung des Bund: −tanh(z). Nach starkem Ausverkauf long, nach Rally short.", TAN],
  ["FUEL", "Makro-Richtung", "Vier Brennstoffe der Zinsen: Konjunktur-Überraschungen (CESI), Rohstoff-Momentum, 5y5y-Inflation, eingepreister Zinspfad. Viel Brennstoff = short.", RUST],
  ["RV", "Spread-Bücher", "7 vol-neutrale Länder-Spreads (z. B. Bund vs. OAT): halb Bewertung, halb Carry. Netto-Duration konstruktionsbedingt 0 — verdient, ohne die Richtung zu verändern.", SAGE],
];
fac.forEach((f2, i) => {
  const y = 1.65 + i * 1.06;
  card(s, 0.55, y, 12.2, 0.94, "FFFFFF");
  s.addShape("ellipse", { x: 0.75, y: y + 0.17, w: 0.6, h: 0.6, fill: { color: f2[3] } });
  s.addText(f2[0], { x: 0.75, y: y + 0.17, w: 0.6, h: 0.6, fontFace: F, fontSize: 12, bold: true, color: "FFFFFF", align: "center", valign: "middle", margin: 0 });
  s.addText(f2[1], { x: 1.55, y: y + 0.12, w: 2.2, h: 0.7, fontFace: F, fontSize: 12.5, bold: true, color: PETROL, valign: "middle", margin: 0 });
  s.addText(f2[2], { x: 3.85, y: y + 0.08, w: 8.7, h: 0.8, fontFace: F, fontSize: 10.5, color: "3d4a4f", valign: "middle", margin: 0 });
});
s.addNotes("Gleichgewichtung ist bewusst: Wir behaupten nicht zu wissen, welcher Faktor als nächstes funktioniert. RV liefert null Netto-Duration — er verdient in den Spreads, verwässert aber den Score: Deshalb teilen wir durch 5, auch wenn nur 4 Faktoren Richtung geben. Das ist ein bewusster Demut-Abschlag.");

// ---------- 7 · Formeln ----------
s = p.addSlide();
base(s, "Die Rechnung je Faktor — eine Folie zum Nachrechnen", "Formeln");
const rows = [
  ["LG", "LG = √(s_GR × s_Dichte),  s = 1/(1+max(z,0)), begrenzt auf [0,33; 1]", "z-Scores über 156 Wochen"],
  ["TS", "Netz dicht (z>0):  TS = Mittel[ sign(MA10−MA40), Donchian-20W, sign(52W-Rendite) ]\nNetz locker:  TS = ½·CARRY + ½·REV", "CARRY = tanh(z(10J-Rendite − Euribor 3M))"],
  ["REV", "REV = −tanh( z156( 4-Wochen-Log-Rendite des Bund ) )", "fade der letzten Bewegung"],
  ["FUEL", "FUEL = −¼ Σ tanh(z156) über: CESI, Rohstoff-Mom. 13W, Δ5y5y 13W, Δ Zinspfad 13W", "viel Brennstoff → short"],
  ["RV", "je Buch: ½·(−tanh z156(Spread-Bewegung 26W)) + ½·tanh z156(y_long − y_short)", "7 Bücher, vol-neutral, Netto-Duration 0"],
  ["Score", "PF-5F = [ LG·(1 − 0,25·FIRE) + TS + REV + FUEL + 0 ] / 5   → ±1 → × 20 Jahre", "FIRE = 1 falls κ>2 und S über Median"],
];
let y = 1.62;
rows.forEach((r, i) => {
  const h = r[1].includes("\n") ? 1.06 : 0.78;
  card(s, 0.55, y, 12.2, h, i === 5 ? BGT : "FFFFFF");
  s.addText(r[0], { x: 0.72, y: y + 0.08, w: 1.0, h: h - 0.16, fontFace: F, fontSize: 12.5, bold: true, color: i === 5 ? TAN : PETROL, valign: "middle", margin: 0 });
  s.addText(r[1], { x: 1.8, y: y + 0.08, w: 7.9, h: h - 0.16, fontFace: "Courier New", fontSize: 10, color: "1C2B30", valign: "middle", margin: 0 });
  s.addText(r[2], { x: 9.8, y: y + 0.08, w: 2.8, h: h - 0.16, fontFace: F, fontSize: 9.5, italic: true, color: MUT, valign: "middle", margin: 0 });
  y += h + 0.09;
});
s.addNotes("Diese Folie ist die Referenz für Detailfragen. Alle z-Scores rollierend über 156 Wochen (3 Jahre), tanh drückt alles nach [−1, +1]. Der Backtest verschiebt jede Position um eine Woche und zieht 1 bp Kosten je Umschichtung ab (RV 2 bp).");

// ---------- 8 · RV Beispiel ----------
s = p.addSlide();
base(s, "Faktor RV · Wie ein Spread-Buch verdient", "Beispiel");
card(s, 0.55, 1.65, 6.0, 4.4);
s.addText("Beispiel: Buch „Bund vs. OAT“ (DE–FR)", { x: 0.75, y: 1.85, w: 5.6, h: 0.35, fontFace: F, fontSize: 13.5, bold: true, color: PETROL, margin: 0 });
s.addText([
  { text: "Bewertung: Der DE–FR-Spread hat sich über 26 Wochen stark ausgeweitet → z-Score hoch → „zu billig“, Signal: Spread-Einengung kaufen.", options: { bullet: true, breakLine: true } },
  { text: "Umsetzung vol-neutral: long OAT-Future, short Bund-Future, Stückzahlen so, dass beide Beine gleich viel Risiko tragen.", options: { bullet: true, breakLine: true } },
  { text: "Carry: Frankreich rentiert höher → das Long-Bein trägt laufend mehr → zweite Signalhälfte ebenfalls positiv.", options: { bullet: true, breakLine: true } },
  { text: "Netto-Duration: +Bein und −Bein heben sich auf → 0. Das Buch verdient am Spread, nicht an der Zinsrichtung.", options: { bullet: true } },
], { x: 0.75, y: 2.3, w: 5.6, h: 3.6, fontFace: F, fontSize: 11.5, color: "3d4a4f", paraSpaceAfter: 9, margin: 0 });
card(s, 6.8, 1.65, 5.95, 4.4);
s.addText("Die 7 Bücher", { x: 7.0, y: 1.85, w: 5.5, h: 0.35, fontFace: F, fontSize: 13.5, bold: true, color: PETROL, margin: 0 });
const books = ["DE 2J vs. 10J (Steilheit)", "DE 10J vs. 30J (Steilheit)", "DE vs. US 10J", "DE vs. IT 10J", "DE vs. FR 10J", "DE vs. ES 10J", "US 2J vs. 10J (Steilheit)"];
books.forEach((b, i) => {
  s.addText("▪  " + b, { x: 7.0, y: 2.3 + i * 0.4, w: 5.5, h: 0.35, fontFace: F, fontSize: 11.5, color: "3d4a4f", margin: 0 });
});
s.addText("Signal je Buch: ½ Bewertung + ½ Carry · Kosten 2 bp · Beitrag zur Netto-Duration: 0",
  { x: 7.0, y: 5.35, w: 5.5, h: 0.55, fontFace: F, fontSize: 10.5, italic: true, color: MUT, margin: 0 });
s.addText("Warum „Spread breit = Bund short, OAT long“? Weil der Spread sich einengt, wenn OAT aufholt ODER der Bund nachgibt — wir verdienen in beiden Fällen; die Richtung des Zinsniveaus ist egal.",
  { x: 0.55, y: 6.25, w: 12.2, h: 0.6, fontFace: F, fontSize: 10.5, color: MUT, italic: true, margin: 0 });
s.addNotes("Häufigste Frage: Warum steht RV meist bei 0 im Score? Antwort: RV IST aktiv und verdient in den Spread-Büchern — aber sein Beitrag zur NETTO-Duration ist konstruktionsbedingt null, deshalb erscheint er in der Score-Zeile als 0. Er ist der fünfte Stimmberechtigte, der sich bei der Richtungsfrage enthält.");

// ---------- 9 · FIRE ----------
s = p.addSlide();
base(s, "Die FIRE-Bremse · Perkolation als Frühwarnung", "Risikokontrolle");
s.addImage({ path: `${CI}/fire_map.png`, x: 0.55, y: 1.62, w: 7.45, h: 5.3 });
card(s, 8.25, 1.62, 4.5, 3.1);
s.addText("Wann es brennt", { x: 8.45, y: 1.8, w: 4.1, h: 0.3, fontFace: F, fontSize: 13, bold: true, color: PETROL, margin: 0 });
s.addText([
  { text: "FIRE = an, wenn κ > 2 (Wald trocken) UND der Riesencluster über seinen Median wächst (Feuer breitet sich aus).", options: { bullet: true, breakLine: true } },
  { text: "Dann wird nur der Long-Faktor LG um 25 % gekürzt — die Trendfaktoren dürfen weiterarbeiten.", options: { bullet: true, breakLine: true } },
  { text: "Drei Stufen: nicht trocken (κ < 8, z. B. 2013/14), trocken (8 ≤ κ < 10, z. B. 2017–19), sehr trocken (κ ≥ 10) — 2008, 2011, 2020, 2022 hängen alle Märkte zusammen; genau die Jahre, in denen „strukturell long“ wehtat. 2026 ist wieder sehr trocken.", options: { bullet: true } },
], { x: 8.45, y: 2.15, w: 4.1, h: 2.5, fontFace: F, fontSize: 10.5, color: "3d4a4f", paraSpaceAfter: 7, margin: 0 });
card(s, 8.25, 4.9, 4.5, 2.02, BGT);
s.addText("Wirkung im Backtest", { x: 8.45, y: 5.06, w: 4.1, h: 0.3, fontFace: F, fontSize: 12.5, bold: true, color: PETROL, margin: 0 });
s.addText("Die Bremse kostet keine Rendite-Qualität (Sharpe 0,61 mit wie ohne), senkt aber Verluste in Stressjahren — 2022 bleibt das Buch positiv (+0,9 %), der Bund-Future verliert ~18 %. Eine Versicherung, deren Prämie im Mittel null ist.",
  { x: 8.45, y: 5.38, w: 4.1, h: 1.45, fontFace: F, fontSize: 10, color: "3d4a4f", margin: 0 });
s.addNotes("FIRE ist bewusst NICHT dasselbe wie TS: TS wählt den Modus (Trend vs. Carry/REV), FIRE kürzt nur die strukturelle Long-Prämie. Zwei verschiedene Fragen: „In welchem Regime sind wir?“ vs. „Droht Ansteckung?“");

// ---------- 10 · Backtest ----------
s = p.addSlide();
base(s, "Backtest seit 2007 — nach Kosten, eine Woche Verzögerung", "Ergebnisse");
s.addImage({ path: `${CI}/backtest.png`, x: 0.55, y: 1.75, w: 8.2, h: 3.25 });
stat(s, 9.0, 1.75, 3.75, "0,61", "Sharpe Duration-Buch (Bund long-only: 0,11)", TEAL);
stat(s, 9.0, 3.3, 3.75, "+23 %", "kumulierte Rendite des Buchs (unge­hebelt, /5)");
stat(s, 9.0, 4.85, 3.75, "+0,9 %", "Ergebnis im Stressjahr 2022 (Bund: −18 %)", TEAL);
card(s, 0.55, 5.25, 8.2, 1.5, BGT);
s.addText("Lesehilfe", { x: 0.75, y: 5.4, w: 7.8, h: 0.3, fontFace: F, fontSize: 12, bold: true, color: PETROL, margin: 0 });
s.addText("Gezeigt ist das ungehebelte Duration-Buch (Score/5 der Faktoren). Im ±20-Jahre-Mandat wird das Ergebnis mit dem Mandats-Hebel skaliert; die Sharpe-Ratio bleibt dabei gleich. Wöchentliche Signale, eine Woche Ausführungsverzögerung, 1 bp Kosten je Umschichtung (RV 2 bp).",
  { x: 0.75, y: 5.72, w: 7.8, h: 0.95, fontFace: F, fontSize: 10.5, color: "3d4a4f", margin: 0 });
s.addNotes("Rechenbeispiel für Fragen: Score +0,22, Bund macht +20 bp auf Wochensicht → Buch verdient 0,22 × 0,2 % = +4,4 bp, mal Mandats-Hebel. Kosten: 1 bp auf die Positionsänderung, nicht auf den Bestand.");

// ---------- 11 · Signalhistorie ----------
s = p.addSlide();
base(s, "Die vier Richtungs-Faktoren seit 2007", "Signalhistorie");
s.addImage({ path: `${CI}/hist_lg.png`, x: 0.55, y: 1.7, w: 6.05, h: 1.6 });
s.addImage({ path: `${CI}/hist_ts.png`, x: 6.75, y: 1.7, w: 6.05, h: 1.6 });
s.addImage({ path: `${CI}/hist_rev.png`, x: 0.55, y: 3.45, w: 6.05, h: 1.6 });
s.addImage({ path: `${CI}/hist_fuel.png`, x: 6.75, y: 3.45, w: 6.05, h: 1.6 });
s.addImage({ path: `${CI}/hist_net.png`, x: 0.55, y: 5.2, w: 8.4, h: 1.75 });
card(s, 9.15, 5.2, 3.6, 1.75, BGT);
s.addText("Muster", { x: 9.32, y: 5.35, w: 3.3, h: 0.28, fontFace: F, fontSize: 11.5, bold: true, color: PETROL, margin: 0 });
s.addText("LG trägt in ruhigen Jahren, TS übernimmt in Trendphasen (2008, 2022), REV und FUEL stabilisieren die Wendepunkte. Netto pendelt das Buch meist zwischen −0,3 und +0,6.",
  { x: 9.32, y: 5.66, w: 3.3, h: 1.2, fontFace: F, fontSize: 9.5, color: "3d4a4f", margin: 0 });
s.addNotes("Blau = long, rostrot = short. Auffällig: LG ist nie short (Konstruktions-Untergrenze 0,33) — die Short-Seite kommt immer von TS, REV oder FUEL.");

// ---------- 12 · 2026 im Detail ----------
s = p.addSlide();
base(s, "2026 im Detail — dichtes Netz, Trend-Modus, Buch defensiv", "Aktuelles Jahr");
s.addImage({ path: `${CI}/detail_2026_clean.png`, x: 0.55, y: 1.7, w: 8.0, h: 3.8 });
card(s, 8.85, 1.7, 3.9, 3.8);
s.addText("Chronologie 2026", { x: 9.02, y: 1.88, w: 3.55, h: 0.3, fontFace: F, fontSize: 12.5, bold: true, color: PETROL, margin: 0 });
s.addText([
  { text: "Jan–Mär: Netz noch locker, Buch leicht long (Carry/REV-Modus).", options: { bullet: true, breakLine: true } },
  { text: "April: Dichte springt über null → TREND-Modus; Bund-Trend zeigt nach unten → TS auf −1.", options: { bullet: true, breakLine: true } },
  { text: "Seit Mai: Buch pendelt um flach bis −0,3; LG (+0,57) hält dagegen.", options: { bullet: true, breakLine: true } },
  { text: "Heute: Score −0,04 ≈ neutral; FIRE aus.", options: { bullet: true } },
], { x: 9.02, y: 2.22, w: 3.55, h: 3.1, fontFace: F, fontSize: 10.5, color: "3d4a4f", paraSpaceAfter: 8, margin: 0 });
card(s, 0.55, 5.7, 12.2, 1.15, BGT);
s.addText("Vergleich: Ein statisches Long-Overlay von +4,4 Jahren (Jahresstart-Empfehlung) stünde YTD bei ≈ −1,2 %. Das gesteuerte Buch steht bei +0,5 % — der Wert liegt 2026 im Vermeiden der Long-Position, nicht im Treffen von Wendepunkten.",
  { x: 0.75, y: 5.92, w: 11.8, h: 0.75, fontFace: F, fontSize: 11.5, color: "3d4a4f", margin: 0 });
s.addNotes("Kernaussage 2026: Der Wert des Programms lag dieses Jahr im Vermeiden der Long-Duration. Seit April dichtes Netz, Trendfolge short, Buch um neutral — während Long-Positionen Geld verloren haben.");

// ---------- 14 · Das Buch heute ----------
s = p.addSlide();
base(s, "Das Buch heute — Freitagsschluss 14.08.2026", "Live");
card(s, 0.55, 1.7, 4.2, 2.9, PETROL);
s.addText("−0,04", { x: 0.75, y: 2.0, w: 3.8, h: 1.0, fontFace: F, fontSize: 54, bold: true, color: "FFFFFF", margin: 0 });
s.addText("PF-5F · gehandeltes Signal", { x: 0.75, y: 3.05, w: 3.8, h: 0.3, fontFace: F, fontSize: 11, color: SAGE, margin: 0 });
s.addText("= −0,8 Jahre Duration · NEUTRAL", { x: 0.75, y: 3.45, w: 3.8, h: 0.4, fontFace: F, fontSize: 14, bold: true, color: TAN, margin: 0 });
s.addText("Vorwoche −0,07 · FIRE aus", { x: 0.75, y: 3.95, w: 3.8, h: 0.3, fontFace: F, fontSize: 10.5, color: "C9D4D8", margin: 0 });
const live = [
  ["LG", "+0,57", "Radius-z −1,0, Dichte-z +2,7 → Skala gedrückt", TEAL],
  ["TS", "−1,00", "TREND-Modus: alle 3 Trendmesser short", RUST],
  ["REV", "+0,23", "fade der jüngsten Abwärtsbewegung", TEAL],
  ["FUEL", "−0,02", "Makro-Brennstoffe neutral", MUT],
  ["RV", "±0,00", "Spread-Bücher aktiv, Netto-Duration 0", MUT],
];
live.forEach((l, i) => {
  const y2 = 1.7 + i * 0.585;
  card(s, 5.0, y2, 7.75, 0.5, "FFFFFF");
  s.addText(l[0], { x: 5.15, y: y2 + 0.05, w: 0.85, h: 0.4, fontFace: F, fontSize: 11.5, bold: true, color: PETROL, valign: "middle", margin: 0 });
  s.addText(l[1], { x: 6.0, y: y2 + 0.05, w: 0.95, h: 0.4, fontFace: F, fontSize: 12.5, bold: true, color: l[3], valign: "middle", margin: 0 });
  s.addText(l[2], { x: 7.05, y: y2 + 0.05, w: 5.55, h: 0.4, fontFace: F, fontSize: 10, color: "3d4a4f", valign: "middle", margin: 0 });
});
s.addText("Rechnung:  [ 0,57·(1−0) + (−1,00) + 0,23 + (−0,02) + 0 ] / 5  =  −0,04   →  × 20 J  =  −0,8 Jahre",
  { x: 5.0, y: 4.75, w: 7.75, h: 0.4, fontFace: "Courier New", fontSize: 11, color: PETROL, bold: true, margin: 0 });
s.addImage({ path: `${CI}/ytd.png`, x: 0.55, y: 5.15, w: 7.4, h: 1.85 });
card(s, 8.2, 5.15, 4.55, 1.85, BGT);
s.addText("YTD 2026", { x: 8.37, y: 5.3, w: 4.2, h: 0.3, fontFace: F, fontSize: 12, bold: true, color: PETROL, margin: 0 });
s.addText([
  { text: "Strategie: +0,5 %  ·  BERP10 (Excess vs. €STR): −1,2 %  ·  Bund long-only: −2,4 %", options: { breakLine: true, bold: true } },
  { text: "BERP10 als Total-Return-Index wird um die Geldmarktverzinsung bereinigt, damit der Vergleich mit dem unfinanzierten Future-Buch fair ist.", options: {} },
], { x: 8.37, y: 5.62, w: 4.2, h: 1.3, fontFace: F, fontSize: 9.5, color: "3d4a4f", paraSpaceAfter: 6, margin: 0 });
s.addNotes("Die Rechnung laut vorlesen — sie ist das beste Mittel gegen Blackbox-Skepsis. LG 0,57 mal (1 minus 0, weil FIRE aus) plus TS −1,00 plus REV 0,23 plus FUEL −0,02 plus RV 0, geteilt durch 5: −0,04. Mal 20 Jahre Mandat: −0,8 Jahre. Kleiner als eine Woche Marktbewegung — wir sind praktisch neutral.");

// ---------- 15 · Fazit (Original-Layout: weiß, Tan-Nummernkacheln) ----------
s = p.addSlide();
base(s, "Fazit");
const sum = [
  ["Systematisch.", "Fünf nachrechenbare Faktoren, wöchentlich, ±20-Jahre-Mandat. Sharpe 0,61 seit 2007 — nach Kosten und mit einer Woche Verzögerung."],
  ["Aktuell neutral.", "Score −0,04 (−0,8 J). Der Wald ist sehr trocken (κ 13), das Netz dicht → Trend-Modus; die Long-Prämie wird bewusst nicht gespielt."],
  ["Vor der Benchmark.", "YTD +0,5 % vs. BERP10 (Excess Return) −1,2 % — der Wert lag 2026 im Vermeiden der Long-Duration."],
  ["Kontrolliert.", "FIRE-Bremse gegen Ansteckung, ±1-Begrenzung, wöchentliche Validierung. Live und überprüfbar: Signale jeden Montag per Mail."],
];
sum.forEach((it, i) => {
  const y2 = 1.55 + i * 1.22;
  s.addShape("rect", { x: 0.7, y: y2, w: 0.52, h: 0.52, fill: { color: TAN } });
  s.addText(String(i + 1), { x: 0.7, y: y2, w: 0.52, h: 0.52, fontFace: F, fontSize: 17, bold: true, color: PETROL, align: "center", valign: "middle", margin: 0 });
  s.addText([
    { text: it[0] + "  ", options: { bold: true } },
    { text: it[1], options: {} },
  ], { x: 1.45, y: y2 - 0.08, w: 11.2, h: 1.0, fontFace: F, fontSize: 13, color: "1C2B30", valign: "top", margin: 0 });
});
s.addText("Als Nächstes: Wochenmail jeden Montag (Signal, Faktoren, Performance vs. BERP10) · Live-Dashboard · Paper für das JFI",
  { x: 0.7, y: 6.5, w: 12.0, h: 0.35, fontFace: F, fontSize: 12, italic: true, color: MUT, margin: 0 });
s.addNotes("Schlussbotschaft: Das Programm tut 2026 genau das, wofür es gebaut wurde — es hält uns aus einer teuren Long-Position heraus.");

p.writeFile({ fileName: "output/duration_overlay_praesentation_STIFTUNG.pptx" })
  .then(() => console.log("Deck geschrieben."));
