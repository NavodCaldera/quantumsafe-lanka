// 6-slide version of the deck: Home, Problem & solution, Architecture,
// Features, Knowledge base, Inference engine. Same theme as build.js.
const pptxgen = require("pptxgenjs");

const SHOTS = "d:/UOM/L3S1/Expert systems/pqc_advisor/docs/screenshots/";
const OUT = process.argv[2] || "QuantumSafe_Lanka_Canva_final_short.pptx";

const K = {
  navy: "1F4E8C", paper: "FFFFFF", paper2: "F6F8FB", amber: "1F4E8C", amberInk: "1F4E8C",
  cyan: "5B8FCF", ink: "1B2A41", soft: "56657A", softDark: "56657A", line: "DCE3EC",
  white: "FFFFFF", cardLine: "C9D7EA", tint: "EEF3FA",
};
const OFFICE = process.env.FONTS === "office";
const HEAD = OFFICE ? "Arial" : "Space Grotesk";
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
function header(slide, eyebrow, title) {
  t(slide, eyebrow, { x: M, y: 0.5, w: CW, h: 0.3, fontSize: 14, bold: true, charSpacing: 3, fontFace: HEAD, color: K.amberInk });
  t(slide, title, { x: M, y: 0.85, w: CW, h: 0.75, fontSize: 32, bold: true, fontFace: HEAD, color: K.ink });
}
function card(slide, x, y, w, h, o = {}) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    x, y, w, h, rectRadius: 0.12,
    fill: { color: o.fill || K.white }, line: { color: o.line || K.line, width: 1 },
    shadow: o.shadow === false ? undefined : { type: "outer", color: "000000", opacity: 0.08, blur: 6, offset: 2, angle: 90 },
  });
}
function badge(slide, x, y, d, label, size) {
  slide.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: K.navy }, line: { type: "none" } });
  t(slide, label, { x, y, w: d, h: d, fontSize: size || 16, bold: true, fontFace: HEAD, color: K.white, align: "center", valign: "middle" });
}
function newSlide(bg, notes) {
  const s = pres.addSlide();
  s.background = { color: bg };
  if (notes) s.addNotes(notes);
  return s;
}

// 1 HOME
{
  const s = newSlide(K.white, "Good morning. My expert system is QuantumSafe Lanka. It helps Sri Lankan organisations find out whether their encryption is ready for quantum computers, and what to do about it. I will cover the problem and my solution, the architecture, the features, the knowledge base and the inference engine, then give a live demonstration.");
  t(s, "CM3610 EXPERT SYSTEMS · BSc (HONS) IN AI", { x: M, y: 0.7, w: CW, h: 0.35, fontSize: 14, bold: true, charSpacing: 3, fontFace: HEAD, color: K.amber });
  t(s, [
    { text: "QuantumSafe", options: { color: K.ink, breakLine: true } },
    { text: "Lanka", options: { color: K.amber } },
  ], { x: M, y: 1.2, w: CW, h: 2.6, fontSize: 80, bold: true, fontFace: HEAD, lineSpacingMultiple: 0.95 });
  t(s, "A post-quantum cryptography readiness expert system for Sri Lankan organisations",
    { x: M, y: 3.95, w: 8.6, h: 0.9, fontSize: 22, color: K.softDark });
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

// 2 PROBLEM AND SOLUTION
{
  const s = newSlide(K.paper, "Quantum computers running Shor's algorithm will break RSA and elliptic-curve cryptography, which protects online banking, LankaPay and government services. Attackers can record encrypted traffic today and decrypt it later. And few people in Sri Lanka can advise on post-quantum migration. My solution is an expert system that captures that expertise. Its key rule is Mosca's theorem: if the years data must stay secret plus the years needed to migrate exceed the years until a quantum computer arrives, the data is already exposed. For a land registry, 30 plus 7 is 37 years, beyond every estimate.");
  header(s, "PROBLEM AND SOLUTION", "Data encrypted today can be read tomorrow");
  const probs = [
    ["Shor breaks RSA & ECC", "Online banking, LankaPay, e-services and e-ID all rely on it."],
    ["Harvest now, decrypt later", "Deeds, medical and bank records must stay secret 10 to 30+ years."],
    ["Expertise is scarce here", "Few post-quantum specialists, while CBSL and the PDPA expect sound security."],
  ];
  const lw = 5.6;
  t(s, "The problem", { x: M, y: 1.95, w: lw, h: 0.4, fontSize: 18, bold: true, fontFace: HEAD, color: K.soft });
  probs.forEach(([a, b], i) => {
    const y = 2.5 + i * 1.4;
    card(s, M, y, lw, 1.22);
    badge(s, M + 0.25, y + 0.31, 0.6, "0" + (i + 1), 15);
    t(s, a, { x: M + 1.05, y: y + 0.18, w: lw - 1.3, h: 0.4, fontSize: 17, bold: true, fontFace: HEAD, color: K.ink });
    t(s, b, { x: M + 1.05, y: y + 0.6, w: lw - 1.3, h: 0.5, fontSize: 14, color: K.soft });
  });
  const rx = M + lw + 0.45, rw = CW - lw - 0.45;
  t(s, "Our solution", { x: rx, y: 1.95, w: rw, h: 0.4, fontSize: 18, bold: true, fontFace: HEAD, color: K.amberInk });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: rx, y: 2.5, w: rw, h: 4.02, rectRadius: 0.15, fill: { color: K.tint }, line: { color: K.cardLine, width: 1 } });
  t(s, "An expert system that encodes post-quantum expertise and advises any Sri Lankan organisation, with reasons.",
    { x: rx + 0.35, y: 2.75, w: rw - 0.7, h: 0.8, fontSize: 16, color: K.ink });
  t(s, "The expert’s key rule · Mosca’s theorem", { x: rx + 0.35, y: 3.65, w: rw - 0.7, h: 0.35, fontSize: 13, bold: true, charSpacing: 1, color: K.soft });
  t(s, [{ text: "x + y > z ", options: { color: K.ink } }, { text: "⇒ exposed", options: { color: K.amber } }],
    { x: rx + 0.35, y: 3.98, w: rw - 0.7, h: 0.6, fontSize: 32, bold: true, fontFace: HEAD });
  t(s, [
    { text: "x", options: { bold: true, color: K.navy } }, { text: " years data must stay secret  ·  ", options: { color: K.soft } },
    { text: "y", options: { bold: true, color: K.navy } }, { text: " years to migrate", options: { color: K.soft, breakLine: true } },
    { text: "z", options: { bold: true, color: K.navy } }, { text: " years until a quantum computer breaks RSA", options: { color: K.soft } },
  ], { x: rx + 0.35, y: 4.68, w: rw - 0.7, h: 0.65, fontSize: 14 });
  card(s, rx + 0.35, 5.45, rw - 0.7, 0.8, { shadow: false, line: K.cardLine });
  t(s, [{ text: "Land Registry: ", options: { bold: true, color: K.ink } },
    { text: "30 + 7 = 37 years, beyond every estimate of z (8, 12, 20)", options: { color: K.soft } }],
    { x: rx + 0.55, y: 5.45, w: rw - 1.1, h: 0.8, fontSize: 14, valign: "middle" });
}

// 3 ARCHITECTURE
{
  const s = newSlide(K.paper2, "This follows the classic anatomy of an expert system from the lectures. The user interface is a Streamlit web app, with a terminal version as a backup. The inference engine is the Experta shell, a CLIPS-style Rete engine in Python. The knowledge base is pure domain knowledge in JSON files, and the engine compiles it into rules at runtime. Because the knowledge is separate from the engine, an expert can add rules without any programming. That is the shell idea: engine plus interface plus a replaceable knowledge base. It is also a client-server system: the browser is the client, and the Python server runs the inference engine and holds the knowledge base. There are two kinds of user: the IT officer who runs a consultation, and the knowledge engineer who edits rules and reads the feedback log to refine the knowledge with the expert, which is MOLE's second step.");
  header(s, "SYSTEM ARCHITECTURE", "User interface · inference engine · knowledge base");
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
  [["Client / server: ", "browser UI is the client; the Python server runs the engine and holds the KB and working memory"],
   ["Two user roles: ", "IT officer consults · knowledge engineer edits rules (validated) and reads the feedback log"]].forEach(([a, b], i) => {
    const x = M + i * (bw2 + 0.35);
    card(s, x, 5.05, bw2, 1.3, { fill: K.white, shadow: false });
    t(s, [{ text: a, options: { bold: true, color: K.ink } }, { text: b, options: { color: K.soft } }],
      { x: x + 0.3, y: 5.25, w: bw2 - 0.6, h: 0.95, fontSize: 15, valign: "middle" });
  });
}

// 4 FEATURES
{
  const s = newSlide(K.paper, "Here is the system for the bank persona. It concludes CRITICAL with certainty 0.89 and shows HIGH and MEDIUM as alternatives. Each feature on the right maps to an essential characteristic from the lectures: the system leads the questioning through its conflict set, explains itself with WHY, HOW and WHY NOT, copes with incomplete information, gives prioritised advice, and lets an expert edit the knowledge. It also verifies its own migration design with propose-and-revise, and if the user rejects a proposal it revises it, like the Design Advisor. It was validated on five Sri Lankan personas, all as the expert expects, and 54 automated tests pass.");
  header(s, "FEATURES", "Every essential ES characteristic, in one system");
  const iw = 6.9, ih = iw * 9 / 16, y = 1.95;
  s.addShape(pres.shapes.RECTANGLE, { x: M, y, w: iw, h: ih, fill: { color: K.white }, line: { color: K.line, width: 1 },
    shadow: { type: "outer", color: "000000", opacity: 0.12, blur: 8, offset: 3, angle: 90 } });
  s.addImage({ path: SHOTS + "s2_results.png", x: M, y, w: iw, h: ih,
    altText: "Results screen: CRITICAL risk with CF 0.89 and alternatives, diagnosis with HOW explanation, Mosca timeline chart" });
  card(s, M, y + ih + 0.3, iw, 0.85, { fill: K.tint, line: K.cardLine, shadow: false });
  t(s, [{ text: "Validated: ", options: { bold: true, color: K.amberInk } },
    { text: "5 Sri Lankan personas as expected · 54 tests pass", options: { color: K.ink } }],
    { x: M + 0.3, y: y + ih + 0.3, w: iw - 0.6, h: 0.85, fontSize: 14, valign: "middle" });
  const feats = [
    ["Leads the interview", "The conflict set picks every question"],
    ["Explains itself", "WHY · HOW · WHY NOT · full trace"],
    ["Handles “I don’t know”", "Assumes a default and lowers the CF"],
    ["Level of assurance", "MYCIN CF, Bayes check, Mosca exposure"],
    ["Prioritised advice", "5 conflict-resolution strategies"],
    ["Propose and revise", "Verifies the design; revises if rejected"],
    ["Editable knowledge", "Rule editor + feedback log, validated"],
  ];
  const rx = M + iw + 0.4, rw = CW - iw - 0.4, fh = 0.62, fg = 0.085;
  feats.forEach(([a, b], i) => {
    const fy = y + i * (fh + fg);
    badge(s, rx, fy + 0.08, 0.46, String(i + 1), 14);
    t(s, a, { x: rx + 0.65, y: fy, w: rw - 0.65, h: 0.32, fontSize: 15, bold: true, fontFace: HEAD, color: K.ink });
    t(s, b, { x: rx + 0.65, y: fy + 0.32, w: rw - 0.65, h: 0.3, fontSize: 13, color: K.soft });
  });
}

// 5 KNOWLEDGE BASE
{
  const s = newSlide(K.paper2, "The knowledge base holds 14 questions, 6 threats and 74 rules, stored as JSON and compiled into Experta rules at runtime. The knowledge comes from published standards: NIST FIPS 203, 204 and 205, the NIST transition guidance, NSA CNSA 2.0, Mosca's theorem and the Sri Lankan regulatory context, plus expert heuristics. I acquired it MOLE-style, cover-and-differentiate, and modelled it with the four KADS layers. Here is a real rule: like MYCIN, conditions first, then the conclusion with a certainty factor, with its rationale and source. A rule's certainty is its CF times the weakest premise, and rules for the same threat combine with the MYCIN formula. As a second opinion the system also applies Bayes' theorem to the same answers, with clearly illustrative probabilities, and shows both side by side. The same knowledge can be viewed as a semantic network and as frames, and four design constraints drive the propose-and-revise step.");
  header(s, "KNOWLEDGE BASE", "Standards and heuristics, encoded as MYCIN-style rules");
  const stats = [["14", "questions"], ["6", "threats"], ["74", "rules (35 + 39)"], ["4", "design constraints"]];
  const sw = (CW - 3 * 0.3) / 4;
  stats.forEach(([n, l], i) => {
    const x = M + i * (sw + 0.3);
    card(s, x, 1.9, sw, 1.0);
    t(s, n, { x: x + 0.3, y: 1.98, w: 1.2, h: 0.82, fontSize: 36, bold: true, fontFace: HEAD, color: K.amberInk, valign: "middle" });
    t(s, l, { x: x + 1.45, y: 1.98, w: sw - 1.6, h: 0.82, fontSize: 15, color: K.ink, valign: "middle" });
  });
  const cw = 6.9, y = 3.2, h = 3.55;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: M, y, w: cw, h, rectRadius: 0.15, fill: { color: K.white }, line: { color: K.line, width: 1 } });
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
    cm(" "),
    cm("because: long-lived secrets on Shor-vulnerable"),
    cm("         key exchange can be recorded today"),
    cm("source:  NIST IR 8547", false),
  ], { x: M + 0.35, y: y + 0.3, w: cw - 0.7, h: h - 0.5, fontSize: 15, fontFace: "Courier New", lineSpacingMultiple: 1.25 });
  const rx = M + cw + 0.4, rw = CW - cw - 0.4;
  t(s, "Knowledge sources", { x: rx, y, w: rw, h: 0.4, fontSize: 17, bold: true, fontFace: HEAD, color: K.ink });
  const items = [
    "NIST FIPS 203 / 204 / 205 and IR 8547",
    "NSA CNSA 2.0 · Mosca (2018) x + y > z",
    "CBSL technology-risk direction · PDPA 2022",
    "Expert heuristics, each with a rationale",
    "Viewed as rules, semantic network and frames",
  ];
  t(s, items.map((x, i) => ({ text: x, options: { bullet: true, breakLine: i < items.length - 1 } })),
    { x: rx, y: y + 0.45, w: rw, h: 1.65, fontSize: 13, color: K.soft, paraSpaceAfter: 4 });
  card(s, rx, y + 2.15, rw, 1.4, { fill: K.tint, line: K.cardLine, shadow: false });
  t(s, "Uncertainty: MYCIN + Bayes check", { x: rx + 0.3, y: y + 2.3, w: rw - 0.6, h: 0.35, fontSize: 15, bold: true, fontFace: HEAD, color: K.amberInk });
  t(s, "CF: 0.9 + 0.6 × (1 − 0.9) = 0.96\nBayes: P(H|e) = 0.85 × 0.30 / 0.57 = 0.45", { x: rx + 0.3, y: y + 2.7, w: rw - 0.6, h: 0.75, fontSize: 14, color: K.ink });
}

// 6 INFERENCE ENGINE
{
  const s = newSlide(K.paper, "This is the cycle from the lecture on how expert systems work. From the client information, the engine forms a conflict set: the rules related to the active goals. Conflict resolution puts them in priority order, and you can switch the strategy live. When the top rule needs information we do not have, the system asks; if the user does not know, it assumes a conservative default at lower certainty, or ignores it. Diagnosis is goal-driven backward chaining like MYCIN. The advice is data-driven forward chaining like XCON. Then, because choosing a strategy is a design task, it uses SALT's propose-and-revise method: propose the best strategy, verify it against design constraints such as the Mosca deadline or a low budget, and revise on a violation. If the user rejects the proposal, it revises again. And it can explain itself at every step. Now, the live demonstration.");
  header(s, "INFERENCE ENGINE", "How it reasons, like a doctor with a patient");
  const steps = [
    ["Conflict set", "All rules for the active goals whose earlier conditions hold"],
    ["Conflict resolution", "Critical, common, simplest, strongest or cheapest first"],
    ["Missing info?", "Ask · assume a default (lower CF) · ignore"],
    ["Diagnose", "Backward chaining like MYCIN: fire rules, combine CFs"],
    ["Advise", "Forward chaining like XCON: risk → actions → strategies"],
    ["Verify & revise", "SALT propose-and-revise: check constraints, revise if rejected"],
  ];
  const g = 0.2, sw = (CW - 5 * g) / 6, y = 1.95;
  steps.forEach(([a, b], i) => {
    const x = M + i * (sw + g);
    card(s, x, y, sw, 3.1, i === 5 ? { fill: K.tint, line: K.amberInk } : {});
    badge(s, x + 0.2, y + 0.25, 0.55, String(i + 1), 18);
    t(s, a, { x: x + 0.2, y: y + 0.95, w: sw - 0.35, h: 0.7, fontSize: 16, bold: true, fontFace: HEAD, color: i === 5 ? K.amberInk : K.ink });
    t(s, b, { x: x + 0.2, y: y + 1.65, w: sw - 0.35, h: 1.35, fontSize: 13, color: K.soft });
  });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: M, y: 5.35, w: CW, h: 1.25, rectRadius: 0.12, fill: { color: K.tint }, line: { color: K.cardLine, width: 1 } });
  t(s, [
    { text: "Explains at every step:  ", options: { bold: true, color: K.amber } },
    { text: "WHY · HOW (rules fired + CF arithmetic) · WHY NOT · full trace", options: { color: K.ink, breakLine: true } },
    { text: "Methods from the lectures:  ", options: { bold: true, color: K.amber } },
    { text: "cover-and-differentiate (MOLE) to diagnose · propose-and-revise (SALT) to design", options: { color: K.ink } },
  ], { x: M + 0.4, y: 5.45, w: CW - 0.8, h: 1.05, fontSize: 15, valign: "middle", paraSpaceAfter: 4 });
}

pres.writeFile({ fileName: OUT }).then((f) => console.log("wrote", f));
