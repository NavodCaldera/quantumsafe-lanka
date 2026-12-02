const pptxgen = require("pptxgenjs");
const path = require("path");

const SHOTS = "d:/UOM/L3S1/Expert systems/pqc_advisor/docs/screenshots/";
const OUT = process.argv[2] || "QuantumSafe_Lanka_Canva.pptx";

const K = {
  // light professional theme: white pages, slate text, one blue accent
  navy: "1F4E8C", navy2: "EEF3FA", paper: "FFFFFF", paper2: "F6F8FB",
  amber: "1F4E8C", amberInk: "1F4E8C", cyan: "5B8FCF", ink: "1B2A41",
  soft: "56657A", softDark: "56657A", line: "DCE3EC", white: "FFFFFF",
  cardLine: "C9D7EA", tint: "EEF3FA",
};
const OFFICE = process.env.FONTS === "office";
const HEAD = OFFICE ? "Arial" : "Space Grotesk"; // Canva has Space Grotesk + Inter built in
const BODY = OFFICE ? "Arial" : "Inter";

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5
pres.title = "QuantumSafe Lanka: CM3610 Expert System";
pres.author = "Helessage Navod Chamindu Caldera";
pres.theme = { headFontFace: HEAD, bodyFontFace: BODY };

const W = 13.333, M = 0.7, CW = W - 2 * M;

function t(slide, text, o) {
  slide.addText(text, Object.assign({ isTextBox: true, margin: 0, fontFace: BODY, valign: "top" }, o));
}
function header(slide, eyebrow, title, dark) {
  t(slide, eyebrow, { x: M, y: 0.5, w: CW, h: 0.3, fontSize: 14, bold: true, charSpacing: 3,
    fontFace: HEAD, color: dark ? K.amber : K.amberInk });
  t(slide, title, { x: M, y: 0.85, w: CW, h: 0.75, fontSize: 32, bold: true, fontFace: HEAD,
    color: dark ? K.paper : K.ink });
}
function card(slide, x, y, w, h, o = {}) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    x, y, w, h, rectRadius: 0.12,
    fill: { color: o.fill || K.white }, line: { color: o.line || K.line, width: 1 },
    shadow: o.shadow === false ? undefined : { type: "outer", color: "000000", opacity: 0.08, blur: 6, offset: 2, angle: 90 },
  });
}
function callout(slide, x, y, w, h, title, text) {
  card(slide, x, y, w, h);
  t(slide, title, { x: x + 0.25, y: y + 0.18, w: w - 0.5, h: 0.35, fontSize: 16, bold: true, fontFace: HEAD, color: K.amberInk });
  t(slide, text, { x: x + 0.25, y: y + 0.55, w: w - 0.5, h: h - 0.7, fontSize: 14, color: K.soft });
}
function table(slide, rows, o) {
  const hdr = rows[0].map((c) => ({ text: c, options: { bold: true, color: K.paper, fill: { color: K.navy }, fontFace: HEAD } }));
  const body = rows.slice(1).map((r, i) => r.map((c, j) => ({
    text: c, options: {
      color: K.ink, bold: j === 0 && o.boldFirst, fill: { color: i % 2 ? K.paper2 : K.white },
    },
  })));
  slide.addTable([hdr, ...body], Object.assign({
    x: M, fontFace: BODY, fontSize: 15, border: { type: "solid", pt: 0.75, color: K.line },
    margin: [4, 8, 4, 8], valign: "middle",
  }, o));
}
function newSlide(bg, section, notes) {
  const s = pres.addSlide({ sectionTitle: section });
  s.background = { color: bg };
  if (notes) s.addNotes(notes);
  return s;
}

const S1 = "1 · The local problem", S2 = "2 · Building the ES", S3 = "3 · The system in action", S4 = "4 · Shell, validation, demo";
pres.addSection({ title: S1 });

// 1 COVER
{
  const s = newSlide(K.white, S1, "Good morning. My expert system is QuantumSafe Lanka. It helps Sri Lankan organisations find out whether their encryption is ready for quantum computers, and what to do about it. I will explain the problem, how the expert system is built, and then give a live demonstration.");
  t(s, "CM3610 EXPERT SYSTEMS · BSc (HONS) IN AI", { x: M, y: 0.7, w: CW, h: 0.35, fontSize: 14, bold: true, charSpacing: 3, fontFace: HEAD, color: K.amber });
  t(s, [
    { text: "QuantumSafe", options: { color: K.ink, breakLine: true } },
    { text: "Lanka", options: { color: K.amber } },
  ], { x: M, y: 1.2, w: CW, h: 2.6, fontSize: 80, bold: true, fontFace: HEAD, lineSpacingMultiple: 0.95 });
  t(s, "A post-quantum cryptography readiness expert system for Sri Lankan organisations",
    { x: M, y: 3.95, w: 8.6, h: 0.9, fontSize: 22, color: K.softDark });
  // quantum motif: concentric rings
  [2.6, 1.9, 1.2].forEach((d, i) => s.addShape(pres.shapes.OVAL, {
    x: 10.6 - d / 2, y: 2.6 - d / 2, w: d, h: d, fill: { type: "none" },
    line: { color: i === 2 ? K.navy : K.cyan, width: 2, transparency: i === 2 ? 0 : 50 },
  }));
  s.addShape(pres.shapes.OVAL, { x: 10.45, y: 2.45, w: 0.3, h: 0.3, fill: { color: K.amber }, line: { type: "none" } });
  s.addShape(pres.shapes.LINE, { x: M, y: 5.85, w: CW, h: 0, line: { color: K.line, width: 1 } });
  t(s, "Helessage Navod Chamindu Caldera · 235511M", { x: M, y: 6.1, w: 8.5, h: 0.4, fontSize: 16, bold: true, color: K.ink });
  t(s, "Department of Computational Mathematics · University of Moratuwa", { x: M, y: 6.5, w: 7.5, h: 0.35, fontSize: 12, color: K.softDark });
  t(s, "Experta shell · Python · Streamlit", { x: 8.6, y: 6.5, w: 4.03, h: 0.35, fontSize: 12, color: K.softDark, align: "right" });
}

// 2 PROBLEM
{
  const s = newSlide(K.paper, S1, "Quantum computers running Shor's algorithm will break RSA and elliptic-curve cryptography. That is what protects our online banking, LankaPay transactions and government services. The danger is already here: an attacker can record encrypted traffic today and decrypt it once a quantum computer exists. That is called harvest-now-decrypt-later. And in Sri Lanka there are very few people who can advise an organisation on post-quantum migration. That gap in expertise is exactly what an expert system is for.");
  header(s, "THE LOCAL PROBLEM", "Data encrypted today can be read tomorrow");
  const cards = [
    ["01", "Shor breaks RSA & ECC", "A large quantum computer breaks the public-key cryptography behind online banking, LankaPay, government e-services and e-ID."],
    ["02", "Harvest now, decrypt later", "Attackers can record encrypted traffic today. Land deeds, medical and bank records must stay secret for 10 to 30+ years."],
    ["03", "Expertise is scarce here", "Few post-quantum specialists work in Sri Lanka, while CBSL rules and the PDPA (No. 9 of 2022) expect sound security."],
  ];
  const cw = (CW - 2 * 0.35) / 3;
  cards.forEach(([n, h, b], i) => {
    const x = M + i * (cw + 0.35), y = 2.1;
    card(s, x, y, cw, 4.6);
    t(s, n, { x: x + 0.35, y: y + 0.35, w: 2, h: 0.8, fontSize: 40, bold: true, fontFace: HEAD, color: K.amberInk });
    t(s, h, { x: x + 0.35, y: y + 1.35, w: cw - 0.7, h: 0.9, fontSize: 22, bold: true, fontFace: HEAD, color: K.ink });
    t(s, b, { x: x + 0.35, y: y + 2.35, w: cw - 0.7, h: 2.0, fontSize: 15, color: K.soft, lineSpacingMultiple: 1.2 });
  });
}

// 3 MOSCA
{
  const s = newSlide(K.paper2, S1, "This is the key piece of expert knowledge, from Michele Mosca. If the number of years your data must stay secret, x, plus the years you need to migrate, y, is greater than z, the years until a cryptographically relevant quantum computer exists, then your data is already exposed. Take a Sri Lankan land registry: deeds must stay trustworthy for 30 years or more, and a government migration could take 7 years. 37 years is beyond every estimate of z. So it is critical today, even though the quantum computer does not exist yet. The z values are illustrative assumptions, stored as editable knowledge.");
  t(s, "THE EXPERT’S KEY RULE · MOSCA’S THEOREM", { x: M, y: 0.5, w: CW, h: 0.3, fontSize: 14, bold: true, charSpacing: 3, fontFace: HEAD, color: K.amber });
  t(s, [
    { text: "x + y > z ", options: { color: K.ink } },
    { text: "⇒ exposed", options: { color: K.amber } },
  ], { x: M, y: 0.9, w: CW, h: 1.2, fontSize: 60, bold: true, fontFace: HEAD });
  const defs = [["x", K.cyan, " = years the data must stay secret"], ["y", "6F86A6", " = years needed to migrate the cryptography"], ["z", "B3261E", " = years until a quantum computer can break RSA"]];
  const dw = (CW - 0.6) / 3;
  defs.forEach(([v, c, d], i) => t(s, [
    { text: v, options: { bold: true, color: c } }, { text: d, options: { color: K.soft } },
  ], { x: M + i * (dw + 0.3), y: 2.35, w: dw, h: 0.8, fontSize: 17 }));
  // timeline: 1 year = 0.2778 in (30 yrs = 8.33 in)
  const yr = 8.333 / 30, by = 4.55, bh = 0.58;
  const zs = [[8, "B3261E", "z pessimistic = 8 yrs"], [12, "B7791F", "z moderate = 12 yrs"], [20, "2E7D32", "z optimistic = 20 yrs"]];
  zs.forEach(([z, c, lab], i) => {
    const ly = 3.4 + i * 0.32;
    s.addShape(pres.shapes.LINE, { x: M + z * yr, y: ly + 0.05, w: 0, h: by + bh + 0.15 - ly - 0.05, line: { color: c, width: 3 } });
    t(s, lab, { x: M + z * yr + 0.1, y: ly, w: 2.6, h: 0.28, fontSize: 13, bold: true, color: c });
  });
  s.addShape(pres.shapes.RECTANGLE, { x: M, y: by, w: 30 * yr, h: bh, fill: { color: K.cyan }, line: { type: "none" } });
  s.addShape(pres.shapes.RECTANGLE, { x: M + 30 * yr, y: by, w: 7 * yr, h: bh, fill: { color: "A9BCD6" }, line: { type: "none" } });
  zs.forEach(([z, c]) => s.addShape(pres.shapes.LINE, { x: M + z * yr, y: by, w: 0, h: bh, line: { color: c, width: 3 } }));
  t(s, "y = 7 yrs", { x: M + 30 * yr + 0.12, y: by + 0.13, w: 1.8, h: 0.35, fontSize: 16, bold: true, color: K.ink });
  t(s, "x = 30 years: signed land deeds must stay trustworthy", { x: M, y: by + bh + 0.3, w: 7.5, h: 0.35, fontSize: 15, bold: true, color: K.navy });
  card(s, 9.35, 5.55, 3.28, 1.25, { fill: K.white, line: K.cardLine });
  t(s, "x + y = 37 years", { x: 9.55, y: 5.68, w: 3, h: 0.45, fontSize: 22, bold: true, fontFace: HEAD, color: K.amber });
  t(s, "Exposed in every scenario", { x: 9.55, y: 6.18, w: 3, h: 0.5, fontSize: 15, color: K.ink });
}

pres.addSection({ title: S2 });

// 4 WHY ES
{
  const s = newSlide(K.paper2, S2, "Why not just ask ChatGPT? For security decisions that a bank board or a regulator will act on, we need explainability and consistency. An expert system explains every conclusion with the rule and its source, gives the same advice for the same situation, states its assumptions when information is missing, and gives alternatives with certainty levels. These are exactly the strengths of expert systems we discussed in Exercise 1 of the lectures.");
  header(s, "WHY AN EXPERT SYSTEM?", "Trustworthy advice needs reasons, not just answers");
  const R = [
    ["Requirement", "Expert system", "LLM chatbot", "Static checklist"],
    ["Explains each conclusion (rule + source)", "Yes", "Partly", "No"],
    ["Same answers give the same advice", "Yes", "No", "Yes"],
    ["Handles “I don’t know” with explicit assumptions", "Yes", "Partly", "No"],
    ["Alternatives with a level of certainty", "Yes", "Partly", "No"],
    ["Asks only the questions that matter", "Yes", "Partly", "No"],
    ["Knowledge a regulator can audit", "Yes", "No", "Partly"],
  ];
  const hdr = R[0].map((c, j) => ({ text: c, options: { bold: true, color: K.paper, fill: { color: K.navy }, fontFace: HEAD, align: j ? "center" : "left" } }));
  const body = R.slice(1).map((r, i) => r.map((c, j) => ({ text: c, options: {
    color: j === 1 ? K.amberInk : K.ink, bold: j === 1, align: j ? "center" : "left",
    fill: { color: i % 2 ? K.paper2 : K.white } } })));
  s.addTable([hdr, ...body], { x: M, y: 1.95, w: CW, colW: [5.35, 2.2, 2.2, 2.183], rowH: 0.56,
    fontFace: BODY, fontSize: 16, border: { type: "solid", pt: 0.75, color: K.line }, margin: [4, 10, 4, 10], valign: "middle" });
  t(s, "Lecture, Exercise 1: explainability, alternative solutions, incomplete information, uncertainty, trustworthiness.",
    { x: M, y: 6.3, w: CW, h: 0.4, fontSize: 12, color: K.soft, italic: true });
}

// 5 ARCHITECTURE
{
  const s = newSlide(K.paper, S2, "This follows the classic anatomy of an expert system from the lectures. The user interface is a Streamlit web app, with a terminal version as a backup. The inference engine is the Experta shell, a CLIPS-style Rete engine in Python. The knowledge base is pure domain knowledge in JSON files, and the engine compiles it into rules at runtime. Because the knowledge is separate from the engine, an expert can add rules through the knowledge acquisition screen without any programming. That is the shell idea: engine plus interface plus a replaceable knowledge base.");
  header(s, "ARCHITECTURE", "User interface · inference engine · knowledge base");
  const boxes = [
    ["User interface", "Streamlit web app + command-line backup. Asks questions, shows WHY / HOW, the conflict set and a downloadable report."],
    ["Inference engine", "Experta Rete shell. Goal-driven diagnosis, forward-chaining advice, conflict resolution, MYCIN certainty factors."],
    ["Knowledge base", "JSON files, compiled into rules at runtime: 14 questions, 6 threats, 35 diagnostic + 39 advisory rules."],
  ];
  const gap = 0.7, bw = (CW - 2 * gap) / 3, y = 1.95, h = 2.75;
  boxes.forEach(([hh, b], i) => {
    const x = M + i * (bw + gap);
    card(s, x, y, bw, h, { line: i === 1 ? K.amberInk : K.line, fill: i === 1 ? K.tint : K.white });
    t(s, hh, { x: x + 0.3, y: y + 0.3, w: bw - 0.6, h: 0.5, fontSize: 22, bold: true, fontFace: HEAD, color: i === 1 ? K.amberInk : K.ink });
    t(s, b, { x: x + 0.3, y: y + 0.95, w: bw - 0.6, h: 1.7, fontSize: 15, color: K.soft, lineSpacingMultiple: 1.15 });
    if (i < 2) s.addShape(pres.shapes.LINE, { x: x + bw + 0.1, y: y + h / 2, w: gap - 0.2, h: 0,
      line: { color: K.amberInk, width: 3, endArrowType: "triangle", beginArrowType: i === 0 ? "triangle" : undefined } });
  });
  const bw2 = (CW - 0.35) / 2;
  [["Working memory: ", "Answer · Goal · Need · Evidence · Finding · Conclusion facts"],
   ["Knowledge acquisition: ", "rule editor + consistency validator, so no code changes are needed"]].forEach(([a, b], i) => {
    const x = M + i * (bw2 + 0.35);
    card(s, x, 5.05, bw2, 1.3, { fill: K.paper2, shadow: false });
    t(s, [{ text: a, options: { bold: true, color: K.ink } }, { text: b, options: { color: K.soft } }],
      { x: x + 0.3, y: 5.25, w: bw2 - 0.6, h: 0.95, fontSize: 15, valign: "middle" });
  });
}

// 6 KNOWLEDGE
{
  const s = newSlide(K.paper2, S2, "The knowledge comes from published standards: the NIST post-quantum standards FIPS 203, 204 and 205, the NIST transition guidance, NSA CNSA 2.0, Mosca's theorem, and the Sri Lankan regulatory context. I also encoded expert heuristics, such as \"if nobody knows whether there is a crypto inventory, assume there is none\". I acquired the knowledge in the style of MOLE, cover-and-differentiate, and modelled it with the four KADS layers before coding. The full model, with diagrams, is in the docs folder.");
  header(s, "KNOWLEDGE ENGINEERING", "From standards and heuristics to a KADS model");
  const lw = 6.0;
  t(s, "Knowledge sources", { x: M, y: 1.95, w: lw, h: 0.45, fontSize: 20, bold: true, fontFace: HEAD, color: K.ink });
  const items = [
    "NIST FIPS 203 / 204 / 205: quantum-safe replacements",
    "NIST SP 800-131A, SP 800-208, IR 8547",
    "NSA CNSA 2.0: AES-256 and SHA-384",
    "Mosca (2018): the x + y > z rule",
    "CBSL technology-risk direction · PDPA No. 9 of 2022",
    "Expert heuristics, e.g. “vendor timelines are optimistic”",
  ];
  t(s, items.map((x, i) => ({ text: x, options: { bullet: true, breakLine: i < items.length - 1 } })),
    { x: M, y: 2.5, w: lw, h: 2.9, fontSize: 15, color: K.soft, paraSpaceAfter: 8, margin: [0, 0, 0, 0] });
  t(s, "Method: MOLE-style cover-and-differentiate. Each threat is covered by rules for it and differentiated by rules against it.",
    { x: M, y: 5.6, w: lw, h: 0.8, fontSize: 13, italic: true, color: K.soft });
  const layers = [
    ["Strategic layer", "Goal choice, conflict resolution, critical-first rating"],
    ["Task layer", "Diagnose → rate risk → advise → explain"],
    ["Inference layer", "Profile → threats (CF) → findings → risk → actions"],
    ["Domain layer", "Organisation, system, data, cryptography, threat"],
  ];
  const rx = M + lw + 0.6, rw = CW - lw - 0.6;
  const fills = ["DCE7F5", "E6EEF8", "EEF3FA", "F6F9FD"];
  layers.forEach(([a, b], i) => {
    const y = 1.95 + i * 1.12;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: rx, y, w: rw, h: 1.02, rectRadius: 0.08, fill: { color: fills[i] }, line: { color: K.cardLine, width: 1 } });
    t(s, a, { x: rx + 0.3, y: y + 0.14, w: rw - 0.6, h: 0.4, fontSize: 17, bold: true, fontFace: HEAD, color: K.navy });
    t(s, b, { x: rx + 0.3, y: y + 0.55, w: rw - 0.6, h: 0.4, fontSize: 14, color: K.ink });
  });
  t(s, "KADS four-layer model", { x: rx, y: 6.45, w: rw, h: 0.3, fontSize: 12, color: K.soft, align: "right" });
}

// 7 RULE
{
  const s = newSlide(K.paper, S2, "Here is a real rule from the knowledge base. Like MYCIN, conditions come first, then the conclusion with a certainty factor, and every rule carries its rationale and source, which the system uses for explanations. Uncertainty is handled with the MYCIN calculus: a rule's certainty is its CF times the weakest premise, several rules for the same threat are combined incrementally, and negative rules let the expert rule a threat out. Users can also say how sure they are of an answer, and that propagates through.");
  header(s, "KNOWLEDGE REPRESENTATION · UNCERTAINTY", "A MYCIN-style rule with a certainty factor");
  const cw = 6.9;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: M, y: 1.95, w: cw, h: 4.75, rectRadius: 0.15, fill: { color: K.paper2 }, line: { color: K.line, width: 1 } });
  const kw = (x) => ({ text: x, options: { color: K.amber, bold: true } });
  const pl = (x, br = true) => ({ text: x, options: { color: K.ink, breakLine: br } });
  const cm = (x, br = true) => ({ text: x, options: { color: "6B7A8F", breakLine: br } });
  t(s, [
    kw("RULE H1 "), cm("(harvest-now-decrypt-later)"),
    kw("IF   "), pl("public_key_algo ∈ {RSA, ECC, DH}"),
    kw("AND  "), pl("internet_exposed = yes"),
    kw("AND  "), pl("data_sensitivity = high"),
    kw("AND  "), pl("secrecy_years ≥ 10"),
    kw("THEN "), pl("HNDL exposure  ", false), { text: "CF 0.90", options: { color: K.amber, bold: true, breakLine: true } },
    cm(" ", true),
    cm("because: long-lived secrets on Shor-vulnerable key exchange can be recorded today"),
    cm("source: NIST IR 8547", false),
  ], { x: M + 0.4, y: 2.3, w: cw - 0.8, h: 4.1, fontSize: 16, fontFace: "Courier New", lineSpacingMultiple: 1.3 });
  const rx = M + cw + 0.4, rw = CW - cw - 0.4;
  const cs = [
    ["Premise = weakest answer", "User is unsure of secrecy (0.5):\n0.90 × min(1, 1, 1, 0.5) = 0.45"],
    ["Combine evidence (MYCIN)", "Rules A1 + A2 for the same threat:\n0.9 + 0.6 × (1 − 0.9) = 0.96"],
    ["Negative evidence", "Already using ML-KEM: CF −0.80, so the threat is ruled out"],
  ];
  cs.forEach(([a, b], i) => callout(s, rx, 1.95 + i * 1.65, rw, 1.45, a, b));
}

// 8 REASONING
{
  const s = newSlide(K.paper, S2, "This is the cycle from the lecture on how expert systems work. From the client information, the engine forms a conflict set: the rules related to the active goals. Conflict resolution puts them in priority order, and you can switch the strategy live. When the top rule needs information we do not have, the system asks; if the user does not know, it assumes a conservative default at lower certainty, or ignores it. Diagnosis is goal-driven backward chaining like MYCIN. The advice is data-driven forward chaining like XCON. And it can explain itself at every step.");
  header(s, "INFERENCE ENGINE", "How it reasons, like a doctor with a patient");
  const steps = [
    ["Conflict set", "All rules for the active goals whose earlier conditions hold"],
    ["Conflict resolution", "Critical, common, simplest, strongest or cheapest first"],
    ["Missing info?", "Ask · assume a default (lower CF) · ignore"],
    ["Diagnose", "Backward chaining like MYCIN: fire rules, combine CFs"],
    ["Advise", "Forward chaining like XCON: risk → actions → strategies"],
  ];
  const g = 0.25, sw = (CW - 4 * g) / 5, y = 1.95;
  steps.forEach(([a, b], i) => {
    const x = M + i * (sw + g);
    card(s, x, y, sw, 3.1);
    s.addShape(pres.shapes.OVAL, { x: x + 0.25, y: y + 0.25, w: 0.6, h: 0.6, fill: { color: K.navy }, line: { type: "none" } });
    t(s, String(i + 1), { x: x + 0.25, y: y + 0.25, w: 0.6, h: 0.6, fontSize: 20, bold: true, fontFace: HEAD, color: K.white, align: "center", valign: "middle" });
    t(s, a, { x: x + 0.25, y: y + 1.0, w: sw - 0.5, h: 0.7, fontSize: 17, bold: true, fontFace: HEAD, color: K.ink });
    t(s, b, { x: x + 0.25, y: y + 1.7, w: sw - 0.45, h: 1.3, fontSize: 14, color: K.soft });
  });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: M, y: 5.35, w: CW, h: 1.25, rectRadius: 0.12, fill: { color: K.tint }, line: { color: K.cardLine, width: 1 } });
  t(s, [
    { text: "Explains at every step:  ", options: { bold: true, color: K.amber } },
    { text: "WHY (the rule being pursued) · HOW (rules fired + CF arithmetic) · WHY NOT (the failed condition) · full trace", options: { color: K.ink } },
  ], { x: M + 0.4, y: 5.45, w: CW - 0.8, h: 1.05, fontSize: 16, valign: "middle" });
}

// 9 CHARACTERISTICS
{
  const s = newSlide(K.paper2, S2, "The assignment asks us to demonstrate the essential characteristics of an expert system. This table maps every characteristic from the lecture slides to a concrete feature, and I will show each one in the live demo.");
  header(s, "ESSENTIAL CHARACTERISTICS OF AN ES", "All essential characteristics");
  table(s, [
    ["Characteristic", "In QuantumSafe Lanka"],
    ["Narrow domain", "Quantum risk of the cryptography in one system"],
    ["Dominates asking questions", "The conflict set chooses every question; the user only answers"],
    ["Incomplete information", "Ask · “I don’t know” → assume (lower CF) · Skip or Conclude now → ignore"],
    ["Alternative solutions", "Alternative risk levels; best and alternative migration strategies"],
    ["Level of assurance", "MYCIN CFs, the user’s own confidence, Mosca exposure probability"],
    ["Recommendations", "Prioritised action plan instead of one exact answer"],
    ["Heuristics & experience", "Expert rules of thumb, each with a rationale and source"],
    ["Explainability", "WHY · HOW · WHY NOT · full inference trace · report"],
    ["Conflict resolution", "5 strategies change both question order and advice order"],
    ["Backward + forward chaining", "Goal-driven diagnosis (MYCIN) + data-driven advice (XCON)"],
    ["ES philosophy / shell", "Domain KB in JSON, separate from the engine; editable rules"],
  ], { y: 1.8, w: CW, colW: [3.6, CW - 3.6], rowH: 0.42, fontSize: 14, boldFirst: true });
}

pres.addSection({ title: S3 });

function shotSlide(bg, eyebrow, title, img, alt, calls, notes) {
  const s = newSlide(bg, S3, notes);
  header(s, eyebrow, title);
  const iw = 8.0, ih = 4.5, y = 1.95;
  s.addShape(pres.shapes.RECTANGLE, { x: M, y, w: iw, h: ih, fill: { color: K.white }, line: { color: K.line, width: 1 },
    shadow: { type: "outer", color: "000000", opacity: 0.12, blur: 8, offset: 3, angle: 90 } });
  s.addImage({ path: SHOTS + img, x: M, y, w: iw, h: ih, altText: alt });
  const rx = M + iw + 0.4, rw = CW - iw - 0.4, ch = 1.38, g = 0.18;
  calls.forEach(([a, b], i) => callout(s, rx, y + i * (ch + g), rw, ch, a, b));
  return s;
}

// 10
shotSlide(K.paper2, "THE SYSTEM · CONSULTATION", "The ES leads the interview", "s1_question.png",
  "Consultation screen: a question, the WHY explanation, the ranked conflict set and working memory",
  [["WHY?", "Shows the goal, the rule being pursued, known conditions and the rule’s source"],
   ["Conflict set", "Pending rules ranked by the chosen strategy; the top rule picks the next question"],
   ["Working memory", "Each fact is tagged given, assumed or ignored, with its CF"]],
  "Here is the consultation screen. The system decides what to ask. The WHY button explains the question: it is pursuing rule H1 to establish harvest-now-decrypt-later exposure, two conditions are already known, and it needs to know whether traffic crosses the internet. On the right is the live conflict set, ranked by the current strategy, and the working memory with every fact and how certain it is.");

// 11
shotSlide(K.paper, "THE SYSTEM · RESULTS", "Risk, certainty and explanations", "s2_results.png",
  "Results screen: CRITICAL risk banner with CF 0.89 and alternatives, diagnosis with HOW explanation, Mosca timeline chart",
  [["Level of assurance", "CRITICAL at CF 0.89, with HIGH and MEDIUM as alternatives"],
   ["HOW?", "Each finding lists the rules fired, the answers used and the MYCIN arithmetic"],
   ["Mosca chart", "x + y = 21 years against three scenarios for z"]],
  "For the bank persona the system concludes CRITICAL with certainty 0.89, and it also shows the alternative assessments, high and medium, with their certainty. Each finding has a HOW button showing which rules fired, with which answers, and the MYCIN combination. The Mosca chart shows that x plus y is 21 years, beyond every scenario for the arrival of a quantum computer.");

// 12 ADVICE
{
  const s = newSlide(K.paper2, S3, "The advice is produced by forward chaining. The Experta agenda fires the recommendation rules in the order chosen by the conflict-resolution strategy, so critical-first puts hybrid post-quantum TLS first, while cheapest-first would put low-cost actions first. On the right is the knowledge acquisition screen: an expert can add or edit a rule without programming, and the validator rejects anything inconsistent, such as an unknown attribute or a hypothesis that could never be concluded.");
  header(s, "THE SYSTEM · ADVICE AND KNOWLEDGE ACQUISITION", "Prioritised advice · editable knowledge");
  const iw = (CW - 0.4) / 2, ih = iw * 9 / 16, y = 1.95;
  [["s4_recommendations.png", "Recommended actions ordered by the Critical-first strategy, each with CF, priority, cost and effort",
    "Forward chaining fires advice in conflict-resolution order. Switch to “Cheapest first” and the order changes."],
   ["s6_kb_editor.png", "Knowledge Base tab: rule counts, validation status and the knowledge acquisition rule editor",
    "The knowledge acquisition editor adds rules with no code. The validator blocks inconsistent knowledge."]].forEach(([img, alt, cap], i) => {
    const x = M + i * (iw + 0.4);
    s.addShape(pres.shapes.RECTANGLE, { x, y, w: iw, h: ih, fill: { color: K.white }, line: { color: K.line, width: 1 },
      shadow: { type: "outer", color: "000000", opacity: 0.12, blur: 8, offset: 3, angle: 90 } });
    s.addImage({ path: SHOTS + img, x, y, w: iw, h: ih, altText: alt });
    t(s, cap, { x, y: y + ih + 0.25, w: iw, h: 0.7, fontSize: 14, color: K.soft });
  });
}

pres.addSection({ title: S4 });

// 13 SHELL
{
  const s = newSlide(K.paper, S4, "The first part of the assignment was to search for shells. I compared CLIPS, Jess, Drools, Pyke, SWI-Prolog and Experta. Pyke, which a senior also tried, does not run on modern Python. I chose Experta because it gives CLIPS-style rules in Python, so the web interface and tests live in the same language. It needed engineering: I lifted its broken dependency pin so it runs on Python 3.12, implemented goal-driven backward chaining with goal facts, and plugged my conflict-resolution strategies into its agenda.");
  header(s, "EXPERT SYSTEM SHELL", "Shells surveyed, Experta chosen");
  const R = [["Shell", "Finding"], ["CLIPS (NASA)", "The reference Rete shell; C based"], ["Jess / Drools", "Java; licence or enterprise weight"],
    ["Pyke", "Stuck on old Python, so rejected"], ["SWI-Prolog", "Native backward chaining; weak UI"], ["Experta", "CLIPS-style rules in Python, chosen"]];
  const tw = 7.2;
  const hdr = R[0].map((c) => ({ text: c, options: { bold: true, color: K.paper, fill: { color: K.navy }, fontFace: HEAD } }));
  const body = R.slice(1).map((r, i) => r.map((c, j) => {
    const chosen = i === 4;
    return { text: c, options: { bold: j === 0 || chosen, color: chosen ? K.amberInk : K.ink, fill: { color: chosen ? K.tint : (i % 2 ? K.paper2 : K.white) } } };
  }));
  s.addTable([hdr, ...body], { x: M, y: 1.95, w: tw, colW: [2.3, tw - 2.3], rowH: 0.62, fontFace: BODY, fontSize: 16,
    border: { type: "solid", pt: 0.75, color: K.line }, margin: [4, 10, 4, 10], valign: "middle" });
  const rx = M + tw + 0.5, rw = CW - tw - 0.5;
  t(s, "Engineering we added", { x: rx, y: 1.95, w: rw, h: 0.45, fontSize: 20, bold: true, fontFace: HEAD, color: K.ink });
  [["Runs on Python 3.12", "Lifted Experta’s broken frozendict pin"], ["Backward chaining", "Goal + Need facts on a forward Rete engine"],
   ["Real conflict resolution", "Custom agenda strategy inside the shell"]].forEach(([a, b], i) => callout(s, rx, 2.55 + i * 1.35, rw, 1.18, a, b));
}

// 14 VALIDATION
{
  const s = newSlide(K.paper2, S4, "I validated the system with five Sri Lankan personas, each with the conclusion an expert would expect. All five match. The hospital case is interesting: the IT officer did not know several technical details, so the system made assumptions, lowered its certainty, and reports MEDIUM with HIGH and CRITICAL as alternatives. That is honest expert behaviour, and answering the unknowns makes it escalate. There are 42 automated tests covering the certainty calculus, knowledge-base validation, chaining, conflict resolution, incomplete information, explanations and the user interface.");
  header(s, "VALIDATION", "Five local cases, all as the expert expects");
  const R = [["Local persona", "System says", "Key reason"],
    ["Bank internet-banking portal", "CRITICAL 0.89", "Harvest risk + Mosca"],
    ["Land Registry deeds archive", "CRITICAL 0.84", "Signature forgery"],
    ["Hospital, many “don’t know”s", "MEDIUM 0.57", "Assumptions lower CF"],
    ["Colombo SME web shop", "LOW 0.70", "Short-lived data"],
    ["Legacy university system", "CRITICAL 0.90", "RSA-1024, 3DES, SHA-1"]];
  const tw = 8.3;
  const lvl = { CRITICAL: "B3261E", MEDIUM: "B7791F", LOW: "2E7D32" };
  const hdr = R[0].map((c) => ({ text: c, options: { bold: true, color: K.paper, fill: { color: K.navy }, fontFace: HEAD } }));
  const body = R.slice(1).map((r, i) => r.map((c, j) => ({ text: c, options: {
    color: j === 1 ? lvl[c.split(" ")[0]] : K.ink, bold: j === 1, fill: { color: i % 2 ? K.paper2 : K.white } } })));
  s.addTable([hdr, ...body], { x: M, y: 1.95, w: tw, colW: [3.6, 2.0, 2.7], rowH: 0.7, fontFace: BODY, fontSize: 15,
    border: { type: "solid", pt: 0.75, color: K.line }, margin: [4, 10, 4, 10], valign: "middle" });
  const rx = M + tw + 0.45, rw = CW - tw - 0.45;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: rx, y: 1.95, w: rw, h: 4.2, rectRadius: 0.15, fill: { color: K.tint }, line: { color: K.cardLine, width: 1 } });
  t(s, "42", { x: rx + 0.35, y: 2.25, w: rw - 0.7, h: 1.3, fontSize: 72, bold: true, fontFace: HEAD, color: K.amber });
  t(s, "automated tests pass", { x: rx + 0.35, y: 3.6, w: rw - 0.7, h: 0.75, fontSize: 18, bold: true, color: K.ink });
  t(s, "CF calculus, KB validation, chaining, strategies, incomplete information, explanations and UI",
    { x: rx + 0.35, y: 4.5, w: rw - 0.7, h: 1.5, fontSize: 14, color: K.softDark });
}

// 15 DEMO
{
  const s = newSlide(K.white, S4, "Now the live demonstration. Follow docs/demo_script.md. If the web app fails, run python cli.py --case land in the terminal as the backup.");
  t(s, "LIVE DEMONSTRATION", { x: M, y: 0.8, w: CW, h: 0.3, fontSize: 14, bold: true, charSpacing: 3, fontFace: HEAD, color: K.navy });
  t(s, "Let’s consult the expert", { x: M, y: 1.15, w: CW, h: 1.0, fontSize: 48, bold: true, fontFace: HEAD, color: K.ink });
  const steps = [
    "Answer questions, then ask WHY, and watch the conflict set",
    "Switch the conflict-resolution strategy mid-interview",
    "Say “I don’t know”: the ES assumes a default and lowers its CF",
    "Bank persona: risk, alternatives, HOW / WHY NOT, Mosca, advice",
    "Goal-driven run: an already post-quantum system needs only 4 questions",
    "Add a new rule live in the knowledge acquisition editor",
  ];
  steps.forEach((st, i) => {
    const y = 2.55 + i * 0.7;
    s.addShape(pres.shapes.OVAL, { x: M, y, w: 0.5, h: 0.5, fill: { color: K.navy }, line: { type: "none" } });
    t(s, String(i + 1), { x: M, y, w: 0.5, h: 0.5, fontSize: 16, bold: true, fontFace: HEAD, color: K.white, align: "center", valign: "middle" });
    t(s, st, { x: M + 0.75, y, w: CW - 0.75, h: 0.5, fontSize: 20, color: K.ink, valign: "middle" });
  });
}

// 16 THANKS
{
  const s = newSlide(K.white, S4, "To summarise: QuantumSafe Lanka addresses a real and urgent local problem, demonstrates every essential characteristic of an expert system from the lectures, and is built on a genuine shell with a separate, editable knowledge base. Thank you. I am happy to take questions.");
  t(s, "SUMMARY", { x: M, y: 0.7, w: CW, h: 0.3, fontSize: 14, bold: true, charSpacing: 3, fontFace: HEAD, color: K.amber });
  t(s, [{ text: "Thank you. ", options: { color: K.ink } }, { text: "Questions?", options: { color: K.amber } }],
    { x: M, y: 1.1, w: CW, h: 1.3, fontSize: 60, bold: true, fontFace: HEAD });
  const cards = [["Local", "Quantum risk for Sri Lankan banks, registries, hospitals and SMEs"],
    ["Expert", "Every lecture characteristic: chaining, conflict resolution, CFs, explanations"],
    ["Engineered", "Experta shell, JSON knowledge base, web UI, 42 passing tests"]];
  const cw = (CW - 0.7) / 3;
  cards.forEach(([a, b], i) => {
    const x = M + i * (cw + 0.35);
    card(s, x, 4.1, cw, 2.5, { fill: K.paper2, line: K.line });
    t(s, a, { x: x + 0.35, y: 4.4, w: cw - 0.7, h: 0.55, fontSize: 24, bold: true, fontFace: HEAD, color: K.amber });
    t(s, b, { x: x + 0.35, y: 5.05, w: cw - 0.7, h: 1.4, fontSize: 15, color: K.softDark, lineSpacingMultiple: 1.15 });
  });
}

pres.writeFile({ fileName: OUT }).then((f) => console.log("wrote", f));
