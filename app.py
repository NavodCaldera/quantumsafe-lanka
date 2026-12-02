"""QuantumSafe Lanka: Streamlit user interface (the UI layer of the expert system).

Run:  .venv/Scripts/streamlit run app.py
"""
from __future__ import annotations

import copy
import html

import streamlit as st

from advisor import Consultation, KBError, load_kb
from advisor import feedback
from advisor.bayes import compare as bayes_compare
from advisor.demo import answer_from_case, load_cases
from advisor.explain import how, rule_text, why_not
from advisor.kb import IGNORED
from advisor.report import markdown_report
from advisor.revise import applicable_reasons, propose_and_revise
from advisor.strategies import STRATEGIES

st.set_page_config(page_title="QuantumSafe Lanka", page_icon=":material/shield_lock:", layout="wide")

st.markdown("""
<style>
/* ---- chrome ---- */
header[data-testid="stHeader"]{background:transparent}
[data-testid="stDecoration"],footer{display:none}
.block-container{padding-top:1.6rem;padding-bottom:3rem;max-width:1400px}
h1,h2,h3,h4{letter-spacing:-0.01em}
/* ---- brand header ---- */
.appbar{display:flex;align-items:center;justify-content:space-between;gap:16px;
  background:linear-gradient(120deg,#0B1F3A 0%,#16366B 60%,#1D4ED8 100%);color:#fff;
  border-radius:14px;padding:18px 24px;margin-bottom:14px;box-shadow:0 6px 20px rgba(11,31,58,.18)}
.appbar .brand{display:flex;align-items:center;gap:14px}
.appbar .logo{width:44px;height:44px;border-radius:12px;background:rgba(255,255,255,.12);
  display:flex;align-items:center;justify-content:center}
.appbar h1{font-size:1.35rem;margin:0;padding:0;color:#fff;font-weight:700}
.appbar .sub{font-size:.85rem;color:#C7D2FE;margin-top:2px}
.appbar .stats{display:flex;gap:10px;flex-wrap:wrap}
.stat{background:rgba(255,255,255,.10);border:1px solid rgba(255,255,255,.18);border-radius:10px;padding:6px 12px;min-width:110px}
.stat .k{font-size:.68rem;text-transform:uppercase;letter-spacing:.06em;color:#BFDBFE}
.stat .v{font-size:.95rem;font-weight:600;color:#fff;white-space:nowrap}
/* ---- sidebar ---- */
.sb-brand{display:flex;align-items:center;gap:10px;margin:-8px 0 4px 0}
.sb-brand b{font-size:1.15rem;color:#fff}
.sb-tag{font-size:.8rem;color:#94A3B8;margin-bottom:10px}
.sb-label{font-size:.7rem;font-weight:700;letter-spacing:.09em;text-transform:uppercase;color:#7DA2D6;margin:14px 0 4px 0}
/* ---- section titles & badges ---- */
.sec{font-size:.75rem;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:#64748B;margin:2px 0 8px 0}
.sec .n{background:#E0E7FF;color:#1E3A8A;border-radius:999px;padding:1px 8px;margin-left:6px;letter-spacing:0}
.qstep{font-size:.8rem;color:#64748B;font-weight:600;margin-top:10px}
.qtext{font-size:1.55rem;font-weight:700;line-height:1.3;color:#0F172A;margin:4px 0 6px 0}
.qhelp{font-size:.92rem;color:#475569;background:#F1F5F9;border-left:3px solid #1D4ED8;border-radius:6px;padding:8px 12px;margin-bottom:10px}
.badge{display:inline-block;padding:3px 10px;border-radius:999px;font-size:.75rem;font-weight:600;margin-right:6px;border:1px solid transparent}
.b-diag{background:#EFF6FF;color:#1D4ED8;border-color:#BFDBFE}.b-adv{background:#FFFBEB;color:#92400E;border-color:#FDE68A}
.b-given{background:#ECFDF5;color:#047857;border-color:#A7F3D0}.b-assumed{background:#FFFBEB;color:#92400E;border-color:#FDE68A}
.b-ignored{background:#F1F5F9;color:#475569;border-color:#E2E8F0}
.wm{display:flex;align-items:center;gap:6px;padding:5px 0;border-bottom:1px dashed #E2E8F0;font-size:.9rem}
.wm code{font-size:.8rem}
.empty{font-size:.88rem;color:#94A3B8;padding:6px 0}
/* ---- results ---- */
.risk{border-radius:14px;padding:20px 24px;color:white;margin-bottom:12px;box-shadow:0 6px 18px rgba(0,0,0,.12)}
.risk .lbl{font-size:.75rem;text-transform:uppercase;letter-spacing:.08em;opacity:.85}
.risk h2{margin:2px 0 6px 0;color:white;font-size:1.7rem}.risk p{margin:4px 0 0 0;color:white}
.cfbar{position:relative;height:8px;background:#E2E8F0;border-radius:6px;margin:6px 0 4px 0}
.cfbar .mid{position:absolute;left:50%;top:-3px;width:2px;height:14px;background:#94A3B8}
.cfbar .pos{position:absolute;left:50%;height:8px;background:linear-gradient(90deg,#10B981,#047857);border-radius:0 6px 6px 0}
.cfbar .neg{position:absolute;height:8px;background:#94A3B8;border-radius:6px 0 0 6px}
.small{font-size:.82rem;color:#64748B}
.dots{letter-spacing:2px;color:#1D4ED8}.dots .off{color:#CBD5E1}
</style>""", unsafe_allow_html=True)

SHIELD = ('<svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="#93C5FD" stroke-width="2" '
          'stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>'
          '<rect x="9" y="11" width="6" height="5" rx="1"/><path d="M10 11V9a2 2 0 0 1 4 0v2"/></svg>')

CONFIDENCE = {1.0: "Certain", 0.8: "Fairly sure", 0.5: "Guessing"}


# ===================================================================== state
def kb():
    if "kb" not in st.session_state:
        st.session_state.kb = load_kb()
    return st.session_state.kb


def goals_for(choice: str) -> list[str] | None:
    return None if choice == "ALL" else [choice]


def new_consultation():
    st.session_state.rejections = []
    st.session_state.pop("fb_sent", None)
    st.session_state.c = Consultation(kb(), goals=goals_for(st.session_state.get("goal", "ALL")),
                                      strategy=st.session_state.get("strategy", "severity_first"))


def cons() -> Consultation:
    if "c" not in st.session_state:
        new_consultation()
    return st.session_state.c


def flash(msg: str, kind: str = "info"):
    st.session_state.flash = (msg, kind)


def cf_bar(cf: float) -> str:
    w = abs(cf) * 50
    bar = (f'<div class="pos" style="width:{w}%"></div>' if cf >= 0
           else f'<div class="neg" style="left:{50 - w}%;width:{w}%"></div>')
    return f'<div class="cfbar">{bar}<div class="mid"></div></div>'


def badge(text: str, cls: str) -> str:
    return f'<span class="badge {cls}">{html.escape(text)}</span>'


def section(title: str, count: int | None = None):
    n = f'<span class="n">{count}</span>' if count is not None else ""
    st.markdown(f'<div class="sec">{html.escape(title)}{n}</div>', unsafe_allow_html=True)


def dots(n: int, total: int = 3) -> str:
    return f'<span class="dots">{"●" * n}<span class="off">{"●" * max(0, total - n)}</span></span>'


# =================================================================== sidebar
k = kb()
with st.sidebar:
    st.markdown(f'<div class="sb-brand">{SHIELD}<b>QuantumSafe Lanka</b></div>'
                '<div class="sb-tag">Post-quantum cryptography readiness expert system</div>'
                '<div class="sb-label">Who is using the system?</div>', unsafe_allow_html=True)
    st.segmented_control("User role", ["IT officer", "Knowledge engineer"], default="IT officer", key="role",
                         label_visibility="collapsed",
                         help="IT officer = end user (consultation only). Knowledge engineer = developer / "
                              "administrator (can edit rules and read the feedback log).")
    st.markdown('<div class="sb-label">Consultation settings</div>', unsafe_allow_html=True)

    goal_opts = {"ALL": "Full assessment (all goals)"} | {h: f"Only: {v['name']}" for h, v in k.hypotheses.items()}
    st.selectbox("Consultation goal (backward chaining)", list(goal_opts), format_func=goal_opts.get,
                 key="goal", on_change=new_consultation)
    st.selectbox("Conflict-resolution strategy", list(STRATEGIES), format_func=lambda s: STRATEGIES[s].label,
                 key="strategy")
    st.caption(STRATEGIES[st.session_state.strategy].description)
    c = cons()
    if c.strategy != st.session_state.strategy:
        c.set_strategy(st.session_state.strategy)

    if st.button("New consultation", icon=":material/restart_alt:", width="stretch"):
        new_consultation()
        st.rerun()

    st.markdown('<div class="sb-label">Demo personas</div>', unsafe_allow_html=True)
    cases = load_cases(k)
    case_ids = [x["id"] for x in cases]
    case = cases[case_ids.index(st.selectbox("Persona", case_ids,
                                             format_func=lambda i: cases[case_ids.index(i)]["title"]))]
    st.caption(case["story"])
    d1, d2 = st.columns(2)
    if d1.button("Answer next", icon=":material/skip_next:", width="stretch",
                 help="Answer the current question from this persona"):
        q = cons().next_question()
        if q:
            v = answer_from_case(cons(), q["attr"], case["answers"])
            flash(f"Persona answered **{q['attr']}** = {v}")
        st.rerun()
    if d2.button("Run all", icon=":material/fast_forward:", width="stretch",
                 help="Run the whole consultation for this persona"):
        new_consultation()
        while (q := cons().next_question()):
            answer_from_case(cons(), q["attr"], case["answers"])
        st.rerun()

    c = cons()
    st.markdown('<div class="sb-label">Progress</div>', unsafe_allow_html=True)
    st.progress(min(1.0, len(c.answers) / len(k.questions)),
                text=f"{len(c.answers)} of {len(k.questions)} attributes known")

# ================================================================ app header
c = cons()
_q = c.next_question()
_phase = ("Diagnosis" if _q["phase"] == "diagnosis" else "Advice") if _q else "Complete"
_stats = [("Phase", _phase), ("Strategy", STRATEGIES[c.strategy].label),
          ("Known facts", f"{len(c.answers)} / {len(k.questions)}"), ("Rules in KB", len(k.diag_rules) + len(k.adv_rules))]
st.markdown(
    f'<div class="appbar"><div class="brand"><div class="logo">{SHIELD}</div><div>'
    '<h1>QuantumSafe Lanka</h1><div class="sub">Quantum-risk diagnosis and migration advice for '
    'Sri Lankan organisations · Experta rule engine</div></div></div><div class="stats">'
    + "".join(f'<div class="stat"><div class="k">{a}</div><div class="v">{html.escape(str(b))}</div></div>'
              for a, b in _stats) + "</div></div>", unsafe_allow_html=True)

# ============================================================== flash message
if "flash" in st.session_state:
    msg, kind = st.session_state.pop("flash")
    getattr(st, kind)(msg)

tab_consult, tab_kb, tab_about = st.tabs([":material/stethoscope: Consultation", ":material/neurology: Knowledge base",
                                          ":material/schema: How it works"])


# ============================================================ consultation tab
def render_question(c: Consultation, q: dict):
    qq, attr = q["question"], q["attr"]
    left, right = st.columns([3, 2], gap="large")
    with left, st.container(border=True):
        phase = (badge("Phase 1 · Diagnosis · backward chaining", "b-diag") if q["phase"] == "diagnosis"
                 else badge("Phase 2 · Advice · forward chaining", "b-adv"))
        n = len(c.history)
        st.markdown(phase + badge(f"Pursuing rule {q['rule']}", "b-given") +
                    f'<div class="qstep">QUESTION {n + 1}</div>'
                    f'<div class="qtext">{html.escape(qq["text"])}</div>'
                    f'<div class="qhelp">{html.escape(qq["help"])}</div>', unsafe_allow_html=True)
        choice = st.radio("Your answer", list(qq["options"]), format_func=qq["options"].get,
                          index=None, key=f"ans_{attr}_{n}")
        conf = st.segmented_control("How sure are you of this answer?", options=list(CONFIDENCE),
                                    format_func=CONFIDENCE.get, default=1.0, key=f"conf_{attr}_{n}") or 1.0
        st.write("")
        b = st.columns(4)
        if b[0].button("Answer", icon=":material/check:", type="primary", disabled=choice is None, width="stretch"):
            c.answer(attr, choice, conf)
            st.rerun()
        if qq.get("unknown") and b[1].button("I don't know", icon=":material/help:", width="stretch"):
            u = c.answer_unknown(attr)
            flash(f"Incomplete information → **assumed** {attr} = *{qq['options'][u['value']]}* "
                  f"with CF {u['cf']} ({u['reason']})", "warning")
            st.rerun()
        if qq.get("skippable") and b[2].button("Skip", icon=":material/redo:", width="stretch",
                                               help="Ignore this attribute: rules that need it are dropped"):
            c.skip(attr)
            flash(f"Incomplete information → **ignored** {attr}. Rules that need it are dropped.", "warning")
            st.rerun()
        if b[3].button("Conclude now", icon=":material/flag:", width="stretch"):
            c.finish_now()
            st.rerun()
        with st.expander("**WHY** are you asking this?", icon=":material/lightbulb:", expanded=False):
            st.markdown(q["why"])
        if c.history and st.button("Undo last answer", icon=":material/undo:", type="tertiary"):
            c.undo()
            st.rerun()

    with right:
        render_live_panel(c, q)


def render_live_panel(c: Consultation, q: dict | None):
    rows = c.conflict_set()
    pending = [r for r in rows if r["status"] == "pending"]
    with st.container(border=True):
        section("Conflict set", len(pending))
        st.markdown(f"<span class='small'>Conflict set ranked by <b>{STRATEGIES[c.strategy].label}</b>. "
                    "The top rule decides the next question.</span>", unsafe_allow_html=True)
        if q and q["phase"] == "advice":
            st.caption("Diagnosis is complete. Forward-chaining advisory rules now need more data.")
        table = [{"#": r.get("rank", ""), "rule": r["id"], "goal": r["hypothesis"], "status": r["status"],
                  "waiting for": r["waiting_for"] or "", "CF": r["cf"], "sev": r["severity"], "prior": r["prior"]}
                 for r in rows]
        st.dataframe(table, hide_index=True, width="stretch", height=250,
                     column_config={"#": st.column_config.NumberColumn(width=40),
                                    "CF": st.column_config.NumberColumn(format="%.2f", width=60),
                                    "sev": st.column_config.NumberColumn(width=45),
                                    "prior": st.column_config.NumberColumn(width=50)})

    with st.container(border=True):
        section("Interim findings")
        any_ev = False
        for f in c.findings():
            if f["evidence"]:
                any_ev = True
                st.markdown(f"**{f['name']}** <span class='small'>CF {f['cf']:+.2f} · {f['level']}</span>"
                            f"{cf_bar(f['cf'])}", unsafe_allow_html=True)
        if not any_ev:
            st.markdown('<div class="empty">No rule has fired yet.</div>', unsafe_allow_html=True)

    with st.container(border=True):
        section("Working memory", len(c.answers))
        if not c.answers:
            st.markdown('<div class="empty">Empty: answer the first question.</div>', unsafe_allow_html=True)
        st.markdown("".join(
            f'<div class="wm">{badge(a["mode"], "b-" + a["mode"])}<code>{html.escape(attr)}</code> = '
            f'{html.escape(k.option_label(attr, a["value"]))} <span class="small">(CF {a["cf"]:.1f})</span></div>'
            for attr, a in c.answers.items()), unsafe_allow_html=True)


def mosca_svg(m: dict) -> str:
    W, H, L = 520, 160, 40
    scale = (W - 60) / max(L, m["x_plus_y"] + 3)
    x0 = 30
    xw, yw = m["x"] * scale, m["y"] * scale
    parts = [f'<svg viewBox="0 0 {W} {H}" width="100%" xmlns="http://www.w3.org/2000/svg" font-family="sans-serif" font-size="13">',
             f'<rect x="{x0}" y="40" width="{xw}" height="30" fill="#1a73e8"/>',
             f'<text x="{x0 + 4}" y="60" fill="white">x = {m["x"]} yrs secret</text>',
             f'<rect x="{x0 + xw}" y="40" width="{yw}" height="30" fill="#e8710a"/>',
             f'<text x="{x0 + xw + 4}" y="60" fill="white">y = {m["y"]}</text>']
    colours = {"pessimistic": "#b3261e", "moderate": "#8a5a00", "optimistic": "#137333"}
    for i, (name, s) in enumerate(m["scenarios"].items()):
        zx = x0 + s["z"] * scale
        parts.append(f'<line x1="{zx}" y1="25" x2="{zx}" y2="95" stroke="{colours.get(name, "#333")}" stroke-width="2" stroke-dasharray="5,3"/>')
        parts.append(f'<text x="{zx + 3}" y="{108 + 14 * i}" fill="{colours.get(name, "#333")}">z {name} = {s["z"]} yrs</text>')
    for t in range(0, int((W - 60) / scale) + 1, 5):
        parts.append(f'<text x="{x0 + t * scale - 4}" y="20" fill="#5f6368">{t}</text>')
    parts.append("</svg>")
    return "".join(parts)


def render_results(c: Consultation):
    r = c.results()
    pr = r["primary_risk"]
    if pr:
        alts = " · ".join(f"{a['name']} (CF {a['cf']:.2f})" for a in r["alternative_risks"])
        st.markdown(f"""<div class="risk" style="background:{pr['colour']}">
            <div class="lbl">Overall quantum risk</div><h2>{pr['name']}</h2>
            <p>Certainty factor {pr['cf']:.2f} ({pr['level']}) · rules {', '.join(pr['rules'])}</p>
            <p><b>{html.escape(pr['summary'])}</b></p>
            <p style="font-size:0.85rem">Selected by the critical-first heuristic: the most severe level that is probable (CF ≥ {k.primary_min_cf}).</p>
            {f'<p>Alternative assessments: {alts}</p>' if alts else ''}</div>""", unsafe_allow_html=True)
    else:
        st.error("Not enough information to rate the risk. Answer more questions.")

    if r["assumptions"]:
        st.warning("**Assumptions made (incomplete information):** " + "; ".join(
            f"{a} = *{k.option_label(a, v['value'])}* (CF {v['cf']})" for a, v in r["assumptions"].items())
            + ". Conclusions are less certain. Answer these to sharpen the diagnosis.")
    if r["ignored"]:
        st.info("**Ignored attributes:** " + ", ".join(r["ignored"]) + ". Rules that need them were dropped.")
    if r["not_evaluated"]:
        st.info(f"**Concluded early:** rules {', '.join(r['not_evaluated'])} were not evaluated.")

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Questions asked", f"{r['questions_asked']} / {r['questions_total']}", border=True)
    m2.metric("Rules fired", len(r["trace"]), border=True)
    m3.metric("Findings established", sum(f["established"] for f in r["findings"]), border=True)
    m4.metric("Strategy", STRATEGIES[c.strategy].label, border=True)

    col1, col2 = st.columns([1, 1], gap="large")
    with col1, st.container(border=True):
        st.subheader("Diagnosis", divider="blue")
        for f in r["findings"]:
            tag = (badge("established", "b-assumed") if f["established"] else badge("not established", "b-ignored"))
            st.markdown(f"{tag} **{f['name']}**: CF **{f['cf']:+.2f}** · *{f['level']}*{cf_bar(f['cf'])}",
                        unsafe_allow_html=True)
            with st.expander(f"HOW? · {f['id']}", icon=":material/account_tree:"):
                st.caption(f["description"])
                st.markdown(how(k, f, c.answers))
                if not f["established"] or len(f["evidence"]) < len(k.rules_for(f["id"])):
                    st.markdown("**WHY NOT (other rules)?**")
                    st.markdown(why_not(k, f["id"], c.answers))
    with col2, st.container(border=True):
        st.subheader("Mosca's theorem: x + y > z ?", divider="blue")
        m = r["mosca"]
        if m:
            st.markdown(mosca_svg(m), unsafe_allow_html=True)
            exposed = [n for n, s in m["scenarios"].items() if s["exposed"]]
            st.markdown(f"x + y = **{m['x_plus_y']} years**. Exposed under: **{', '.join(exposed) or 'none'}** scenario(s).  \n"
                        f"Probability a CRQC exists before then ≈ **{m['p_exposed']:.0%}** "
                        "<span class='small'>(illustrative assumption curve in kb/mosca.json)</span>",
                        unsafe_allow_html=True)
        else:
            st.caption("Shelf-life or migration time unknown.")

    render_bayes(c, r)

    st.subheader("Recommended actions", divider="blue")
    st.caption(f"Ordered by conflict resolution: {STRATEGIES[c.strategy].label}")
    if not r["recommendations"]:
        st.caption("No recommendations.")
    for i, rec in enumerate(r["recommendations"], 1):
        with st.container(border=True):
            st.markdown(f"**{i}. {rec['title']}** · CF {rec['cf']:.2f} ({rec['level']}) · "
                        f"priority {rec['priority']} · cost {dots(rec['cost'])} · effort {dots(rec['effort'])}  \n"
                        f"{rec['detail']}  \n<span class='small'>fired by rule(s) {', '.join(rec['rules'])}; "
                        f"CF combination: {' → '.join(rec['steps'])}</span>", unsafe_allow_html=True)

    st.subheader("Migration strategies (alternative solutions)", divider="blue")
    for i, s in enumerate(r["strategies"]):
        body = (f"**{'BEST: ' if i == 0 else f'Alternative {i}: '}{s['title']}** · suitability CF {s['cf']:.2f}  \n"
                f"**Pros:** {s['pros']}  \n**Cons:** {s['cons']}  \n<span class='small'>rules {', '.join(s['rules'])}</span>")
        (st.success if i == 0 else st.info)(body, icon=":material/verified:" if i == 0 else ":material/alt_route:")
    for s in r["rejected_strategies"]:
        st.caption(f"Not advised: {s['title']} (CF {s['cf']:+.2f}, rules {', '.join(s['rules'])})")

    final = render_propose_revise(c, r)

    with st.expander("Advisory conflict set (Experta agenda, in firing order)", icon=":material/shuffle:"):
        st.dataframe([{"order": i + 1, "rule": a.get("id"), "stage": a.get("kind"), "severity/priority": a.get("severity"),
                       "cost": a.get("cost"), "CF": a.get("cf")} for i, a in enumerate(r["advice_agenda"])],
                     hide_index=True, width="stretch")
    with st.expander("Full inference trace (every rule fired, in order)", icon=":material/receipt_long:"):
        st.dataframe([{"#": i + 1, "stage": t["stage"], "rule": t["rule"], "conclusion": t["conclusion"],
                       "premise CF": t["premise_cf"], "CF": t["cf"]} for i, t in enumerate(r["trace"])],
                     hide_index=True, width="stretch")
        for t in r["trace"]:
            st.code(rule_text(k, k.rule(t["rule"])), language=None)

    render_feedback(c, r, final)

    b1, b2 = st.columns(2)
    b1.download_button("Download report (Markdown)", markdown_report(c, st.session_state.get("rejections")), file_name="quantum_readiness_report.md",
                       icon=":material/download:", width="stretch")
    if b2.button("Undo last answer and continue", icon=":material/undo:", width="stretch"):
        c.undo()
        st.session_state.rejections = []
        st.rerun()


def render_bayes(c: Consultation, r: dict):
    rows = bayes_compare(k, r["findings"], c.answers)
    if not rows:
        return
    with st.expander("Second opinion: Bayes' theorem vs MYCIN certainty factors", icon=":material/functions:"):
        st.markdown("The same evidence through **Bayes' theorem**, updated one answer at a time (naive Bayes): "
                    "P(H|e) = P(e|H)·P(H) / P(e), where P(e) = P(e|H)·P(H) + P(e|¬H)·P(¬H). "
                    "<span class='small'>Probabilities in kb/bayes.json are illustrative assumptions. Real values "
                    "would need survey data that does not exist yet, which is why the ES reasons with CFs.</span>",
                    unsafe_allow_html=True)
        st.dataframe([{"hypothesis": b["name"], "prior P(H)": b["prior"], "Bayes P(H | answers)": b["posterior"],
                       "MYCIN CF": b["cf"], "ES verdict": "established" if b["established"] else "not established"}
                      for b in rows], hide_index=True, width="stretch",
                     column_config={"prior P(H)": st.column_config.NumberColumn(format="%.2f"),
                                    "Bayes P(H | answers)": st.column_config.ProgressColumn(
                                        format="%.2f", min_value=0, max_value=1),
                                    "MYCIN CF": st.column_config.NumberColumn(format="%+.2f")})
        pick = st.selectbox("Show the Bayes working for", [b["hyp"] for b in rows],
                            format_func=lambda h: next(b["name"] for b in rows if b["hyp"] == h))
        b = next(x for x in rows if x["hyp"] == pick)
        st.caption(f"Prior P(H) = {b['prior']:.2f}. {b['prior_note']}")
        st.dataframe([{"evidence": s["label"],
                       "observed?": ("skipped (unknown)" if s["skipped"] else
                                     ("yes" if s["present"] else "no") +
                                     (" (assumed)" if s["mode"] == "assumed" else "")),
                       "P(e|H)": None if s["skipped"] else s["p_e_h"],
                       "P(e|¬H)": None if s["skipped"] else s["p_e_not_h"],
                       "P(e)": None if s["skipped"] else s["p_e"],
                       "P(H|e)": s["posterior"]} for s in b["steps"]], hide_index=True, width="stretch",
                     column_config={x: st.column_config.NumberColumn(format="%.3f")
                                    for x in ("P(e|H)", "P(e|¬H)", "P(e)", "P(H|e)")})
        st.caption("A CF measures the *change in belief* an expert attaches to a rule (−1 to +1) and needs no "
                   "priors. A Bayes posterior is a *probability* (0 to 1) and needs P(H), P(e|H) and P(e|¬H) for "
                   "every piece of evidence.")


def render_propose_revise(c: Consultation, r: dict) -> dict | None:
    if not k.revise or not r["strategies"]:
        return None
    rej = st.session_state.setdefault("rejections", [])
    pr = propose_and_revise(k, r, c.answers, rej)
    st.subheader("Propose and revise: verify the migration design", divider="blue")
    st.caption("Choosing a strategy is a design (synthesis) task, so the ES uses SALT's propose-and-revise method: "
               "propose the best candidate, verify it against the design constraints, and revise on a violation. "
               "You can reject the proposal, like a client giving feedback to an expert (Design Advisor).")
    left, right = st.columns([3, 2], gap="large")
    with left:
        p = pr["proposal"]
        if p:
            note = (f"suitability CF {p['cf']:.2f} from the rules" if p["advised"]
                    else "not advised by the rules, but the only design that meets the constraints")
            st.success(f"**Verified proposal: {p['title']}** ({note})  \n**Pros:** {p['pros']}  \n"
                       f"**Cons:** {p['cons']}", icon=":material/task_alt:")
            if p["id"] != r["strategies"][0]["target"] and not rej:
                st.info(f"Verification changed the rules' first choice ({r['strategies'][0]['title']}) "
                        "because it broke a design constraint.", icon=":material/rule:")
            reasons = applicable_reasons(k, p["id"])
            with st.form(f"reject_{len(rej)}", border=True):
                why_r = st.selectbox("Not acceptable? Tell the ES why", list(reasons), format_func=reasons.get)
                if st.form_submit_button("Reject and revise", icon=":material/thumb_down:"):
                    rej.append({"strategy": p["id"], "reason": why_r})
                    st.rerun()
        else:
            st.error("No strategy satisfies your objections. Withdraw a rejection to continue.")
        if rej and st.button("Withdraw last rejection", icon=":material/undo:", type="tertiary"):
            rej.pop()
            st.rerun()
    with right, st.container(border=True):
        section("Active constraints", len(pr["constraints"]))
        if not pr["constraints"]:
            st.markdown('<div class="empty">No constraint applies to this system.</div>', unsafe_allow_html=True)
        relaxed = {x["id"] for x in pr["relaxed"]}
        for x in pr["constraints"]:
            if x["id"] in relaxed:
                tag = badge("relaxed", "b-ignored")
            else:
                tag = badge(x["source"], "b-diag" if x["source"] == "design constraint" else "b-adv")
            st.markdown(f"{tag}**{x['id']} {html.escape(x['name'])}** <code>{html.escape(x['text'])}</code><br>"
                        f"<span class='small'>{html.escape(x['because'])} · priority {x['priority']}</span>",
                        unsafe_allow_html=True)
    with st.expander("Propose → verify → revise trace", icon=":material/sync_alt:", expanded=bool(rej)):
        for i, line in enumerate(pr["log"], 1):
            st.markdown(f"{i}. {line}")
    return pr["proposal"]


def render_feedback(c: Consultation, r: dict, final: dict | None):
    with st.container(border=True):
        section("Feedback")
        if st.session_state.get("fb_sent"):
            st.success("Thank you. The knowledge engineer reviews this log to refine the rules (MOLE step 2).")
            return
        st.markdown("Was this advice useful? Your rating and comment go to the knowledge engineer.")
        with st.form("feedback", border=False):
            rating = st.feedback("thumbs")
            comment = st.text_input("Comment (optional)", placeholder="e.g. our vendor already supports ML-KEM")
            if st.form_submit_button("Send feedback", icon=":material/send:"):
                feedback.record(k, {
                    "useful": None if rating is None else bool(rating), "comment": comment,
                    "risk": r["primary_risk"]["target"] if r["primary_risk"] else None,
                    "rules_best_strategy": r["strategies"][0]["target"] if r["strategies"] else None,
                    "accepted_strategy": final["id"] if final else None,
                    "rejections": st.session_state.get("rejections", []),
                    "answers": {a: v["value"] for a, v in c.answers.items()}})
                st.session_state.fb_sent = True
                st.rerun()


with tab_consult:
    c = cons()
    q = c.next_question()
    if q:
        render_question(c, q)
    else:
        render_results(c)


# ============================================================ knowledge base tab
def rule_editor():
    st.markdown("Add or edit a **diagnostic rule** with no programming. The engine compiles it into Experta "
                "rules on the next consultation (shell = engine + UI + replaceable KB).")
    ids = ["(new rule)"] + [r["id"] for r in k.diag_rules]
    sel = st.selectbox("Rule", ids, key="edit_sel")
    base = (copy.deepcopy(k.rule(sel)) if sel != "(new rule)" else
            {"id": "", "hypothesis": list(k.hypotheses)[0], "cf": 0.5, "prior": 3,
             "if": [{"attr": "sector", "in": []}], "because": "", "source": "Expert interview"})
    key = f"ed_{sel}"
    c1, c2, c3, c4 = st.columns(4)
    rid = c1.text_input("Rule id", base["id"], key=key + "id")
    hyp = c2.selectbox("THEN hypothesis", list(k.hypotheses), index=list(k.hypotheses).index(base["hypothesis"]),
                       format_func=lambda h: k.hypotheses[h]["name"], key=key + "hyp")
    cf = c3.slider("Certainty factor", -1.0, 1.0, float(base["cf"]), 0.05, key=key + "cf")
    prior = c4.slider("Prior (how common)", 1, 5, int(base.get("prior", 3)), key=key + "prior")
    n = st.number_input("Number of conditions", 1, 5, len(base["if"]), key=key + "n")
    conds = []
    attrs = list(k.questions)
    for i in range(int(n)):
        bc = base["if"][i] if i < len(base["if"]) else {"attr": attrs[0], "in": []}
        a, o, v = st.columns([2, 1, 4])
        attr = a.selectbox(f"IF attribute {i + 1}", attrs, index=attrs.index(bc["attr"]), key=f"{key}a{i}")
        op = o.selectbox("is", ["in", "not_in"], index=0 if "in" in bc else 1, key=f"{key}o{i}")
        opts = list(k.questions[attr]["options"])
        default = [x for x in bc.get(op, bc.get("in", bc.get("not_in", []))) if x in opts]
        vals = v.multiselect("values", opts, default=default, format_func=k.questions[attr]["options"].get,
                             key=f"{key}v{i}_{attr}")
        conds.append({"attr": attr, op: vals})
    because = st.text_area("Expert rationale (used in WHY/HOW explanations)", base.get("because", ""), key=key + "bc")
    source = st.text_input("Source", base.get("source", ""), key=key + "src")
    new_rule = {"id": rid.strip(), "hypothesis": hyp, "cf": round(cf, 2), "prior": prior, "if": conds,
                "because": because, "source": source}
    st.code(rule_text(k, new_rule) if all(c.get("in", c.get("not_in")) for c in conds) and rid else "(incomplete rule)",
            language=None)
    s1, s2 = st.columns(2)
    if s1.button("Validate & save rule", icon=":material/save:", type="primary", width="stretch"):
        trial = copy.deepcopy(k)
        trial.diag_rules = [r for r in trial.diag_rules if r["id"] != sel]
        if not new_rule["id"]:
            st.error("Rule id is required.")
            return
        trial.diag_rules.append(new_rule)
        try:
            trial.save_rules()
        except KBError as e:
            st.error("Knowledge base would become inconsistent:\n\n- " + "\n- ".join(e.problems))
            return
        st.session_state.kb = load_kb()
        new_consultation()
        flash(f"Rule {new_rule['id']} saved. The consultation was restarted with the new knowledge.", "success")
        st.rerun()
    if sel != "(new rule)" and s2.button("Delete rule", icon=":material/delete:", width="stretch"):
        trial = copy.deepcopy(k)
        trial.diag_rules = [r for r in trial.diag_rules if r["id"] != sel]
        try:
            trial.save_rules()
        except KBError as e:
            st.error("Cannot delete:\n\n- " + "\n- ".join(e.problems))
            return
        st.session_state.kb = load_kb()
        new_consultation()
        flash(f"Rule {sel} deleted.", "success")
        st.rerun()


def semantic_network_view():
    st.markdown("The same rules drawn as a **semantic network** (nodes = concepts, labelled links = relations) "
                "and a hypothesis as a **frame** (slots and fillers). Rules, networks and frames are different "
                "knowledge representations of the same knowledge; the engine executes the rule form.")
    focus = st.selectbox("Network for", list(k.hypotheses), format_func=lambda h: k.hypotheses[h]["name"],
                         key="sn_focus")
    lines = ['digraph SN { rankdir=LR; node [fontname="Helvetica", fontsize=11, style="rounded,filled"];',
             'edge [fontname="Helvetica", fontsize=9, color="#64748B"];']
    hyp_node = f'"{focus}"'
    lines.append(f'{hyp_node} [shape=box, fillcolor="#FCE8E6", label="{k.hypotheses[focus]["name"]}"];')
    attrs = set()
    for r in k.rules_for(focus):
        rel = "raises" if r["cf"] > 0 else "lowers"
        for cnd in r["if"]:
            vals = cnd.get("in", cnd.get("not_in"))
            node = f'"{cnd["attr"]}"'
            attrs.add(cnd["attr"])
            neg = "NOT " if "not_in" in cnd else ""
            lab = (neg + ", ".join(vals))[:40]
            lines.append(f'{node} -> {hyp_node} [label="{rel} ({r["id"]})\\n{lab}", '
                         f'color="{"#B3261E" if r["cf"] > 0 else "#188038"}"];')
    for a in attrs:
        lines.append(f'"{a}" [shape=ellipse, fillcolor="#E8F0FE"];')
    seen = set()
    for r in k.adv_rules:
        if any(cnd.get("finding") == focus for cnd in r["if"]):
            (kind, target), = r["then"].items()
            if (kind, target) in seen:
                continue
            seen.add((kind, target))
            label = {"risk": "risk level", "recommend": "recommends", "strategy": "suits strategy"}[kind]
            lines.append(f'"{kind}:{target}" [shape=note, fillcolor="#E6F4EA", label="{target}"];')
            lines.append(f'{hyp_node} -> "{kind}:{target}" [label="{label} ({r["id"]})"];')
    lines.append("}")
    st.graphviz_chart("\n".join(lines))
    h = k.hypotheses[focus]
    st.markdown("**Frame**")
    st.dataframe([{"slot": "is_a", "filler": "quantum-risk hypothesis"},
                  {"slot": "name", "filler": h["name"]},
                  {"slot": "severity", "filler": str(h["severity"])},
                  {"slot": "description", "filler": h["description"]},
                  {"slot": "evidence_from (attributes)", "filler": ", ".join(sorted(attrs))},
                  {"slot": "concluded_by (rules)", "filler": ", ".join(r["id"] for r in k.rules_for(focus))},
                  {"slot": "leads_to", "filler": ", ".join(t for _, t in sorted(seen)) or "-"},
                  {"slot": "bayes_prior (if known)",
                   "filler": str(k.bayes.get("hypotheses", {}).get(focus, {}).get("prior", "-"))}],
                 hide_index=True, width="stretch")


def constraints_view():
    if not k.revise:
        st.caption("No propose-and-revise knowledge loaded.")
        return
    st.markdown("Knowledge for **propose-and-revise** (SALT): strategy properties, the design constraints that "
                "verify a proposal, and the reasons a user can give when rejecting one.")
    st.dataframe([{"strategy": sid, **v} for sid, v in k.revise["strategy_properties"].items()],
                 hide_index=True, width="stretch")
    st.dataframe([{"id": d["id"], "constraint": d["name"], "applies when": str(d["when"]),
                   "requires": f"{d['require']['prop']} {d['require']['op']} {d['require']['value']}",
                   "priority": d["priority"], "because": d["because"]} for d in k.revise["design_constraints"]],
                 hide_index=True, width="stretch")


def feedback_view():
    rows = feedback.load(k)
    st.markdown("Feedback from consultations. The knowledge engineer reviews it with the domain expert to "
                "refine rules (MOLE step 2: refine the ES in consultation with the expert).")
    if not rows:
        st.caption("No feedback yet.")
        return
    useful = [x["useful"] for x in rows if x.get("useful") is not None]
    a, b, cc = st.columns(3)
    a.metric("Consultations rated", len(useful), border=True)
    b.metric("Found useful", f"{sum(useful) / len(useful):.0%}" if useful else "-", border=True)
    cc.metric("Strategy revised by user", sum(1 for x in rows if x.get("rejections")), border=True)
    st.dataframe([{"time": x["time"], "useful": x.get("useful"), "risk": x.get("risk"),
                   "rules' strategy": x.get("rules_best_strategy"), "accepted": x.get("accepted_strategy"),
                   "rejections": ", ".join(f"{j['strategy']}:{j['reason']}" for j in x.get("rejections", [])),
                   "comment": x.get("comment", "")} for x in reversed(rows)], hide_index=True, width="stretch")


with tab_kb:
    st.subheader("Knowledge base", divider="blue")
    st.caption("Domain knowledge, kept separate from the inference engine.")
    a, b, cc, d = st.columns(4)
    a.metric("Questions", len(k.questions), border=True)
    b.metric("Hypotheses", len(k.hypotheses), border=True)
    cc.metric("Diagnostic rules", len(k.diag_rules), border=True)
    d.metric("Advisory rules", len(k.adv_rules), border=True)
    problems = k.validate()
    if problems:
        st.error("Consistency problems:\n\n- " + "\n- ".join(problems))
    else:
        st.success("Knowledge base is consistent and complete (validated: ids, attributes, values, CF ranges, "
                   "every hypothesis concludable).")
    engineer = st.session_state.get("role") == "Knowledge engineer"
    names = ["Diagnostic rules (backward)", "Advisory rules (forward)", "Questions & defaults",
             "Semantic network & frames", "Design constraints"]
    if engineer:
        names += ["Knowledge acquisition", "Feedback log"]
    tabs = st.tabs(names)
    t1, t2, t3, t5, t6 = tabs[:5]
    if not engineer:
        st.caption("Rule editing and the feedback log are for the knowledge engineer. Switch the role in the sidebar.")
    with t1:
        for h, hv in k.hypotheses.items():
            with st.expander(f"{hv['name']} · severity {hv['severity']} · {len(k.rules_for(h))} rules"):
                st.caption(hv["description"])
                for r in k.rules_for(h):
                    st.code(rule_text(k, r), language=None)
                    st.caption(f"Rationale: {r['because']} · Source: {r.get('source', '')} · prior {r.get('prior', 3)}")
    with t2:
        for stage in ("risk", "advice"):
            st.markdown(f"**Stage: {stage}**")
            for r in [x for x in k.adv_rules if x["stage"] == stage]:
                st.code(rule_text(k, r), language=None)
    with t3:
        st.dataframe([{"attribute": q["attr"], "question": q["text"],
                       "if 'I don't know' → assume": (f"{q['options'][q['unknown']['value']]} (CF {q['unknown']['cf']})"
                                                      if q.get("unknown") else "must answer"),
                       "can ignore": "yes" if q.get("skippable") else "no"} for q in k.questions.values()],
                     hide_index=True, width="stretch")
    with t5:
        semantic_network_view()
    with t6:
        constraints_view()
    if engineer:
        with tabs[5]:
            rule_editor()
        with tabs[6]:
            feedback_view()


# ============================================================ how it works tab
with tab_about:
    st.subheader("Architecture (anatomy of an expert system)")
    st.graphviz_chart("""
digraph G { rankdir=LR; node [shape=box, style="rounded,filled", fontname="Helvetica", fillcolor="#e8f0fe"];
 user [label="IT officer\\n(user)", shape=ellipse, fillcolor="#fef7e0"];
 expert [label="Domain expert /\\nknowledge engineer", shape=ellipse, fillcolor="#fef7e0"];
 ui [label="User interface\\n(Streamlit web UI / CLI)\\nquestions · WHY · HOW · report"];
 ie [label="Inference engine (Experta Rete shell)\\n• goal-driven (backward) diagnosis\\n• forward-chaining advice\\n• conflict resolution strategies\\n• MYCIN certainty factors\\n• assume / ignore incomplete info", fillcolor="#e6f4ea"];
 kb [label="Knowledge base (JSON)\\nquestions · NDIAG diagnostic rules\\nNADV advisory rules · Mosca curve", fillcolor="#fce8e6"];
 wm [label="Working memory\\nAnswer · Goal · Need\\nEvidence · Finding · Conclusion", fillcolor="#f1f3f4"];
 ka [label="Knowledge acquisition\\n(rule editor + validator)"];
 fb [label="Feedback log\\n(ratings, rejected strategies)", fillcolor="#f1f3f4"];
 user -> ui; ui -> ie [label="facts"]; ie -> ui [label="questions, advice,\\nexplanations"];
 ie -> kb [label="rules compiled\\nat runtime"]; ie -> wm [dir=both]; expert -> ka -> kb;
 ui -> fb; fb -> expert [label="refine (MOLE step 2)", style=dashed];
 subgraph cluster_client { label="Client (browser)"; style=dashed; color="#94a3b8"; user; ui; }
 subgraph cluster_server { label="Server (Python + Experta)"; style=dashed; color="#94a3b8"; ie; kb; wm; ka; fb; } }
""".replace("NDIAG", str(len(k.diag_rules))).replace("NADV", str(len(k.adv_rules))))
    st.subheader("How the essential characteristics of an ES are shown")
    st.markdown("""
| Characteristic (lecture) | In QuantumSafe Lanka |
|---|---|
| Narrow domain | Quantum risk of the cryptography in **one** system |
| Dominates in asking questions | The ES drives the interview; the conflict set decides the next question |
| Incomplete information | **Ask** · **Assume** ("I don't know" → conservative default, lower CF) · **Ignore** (Skip / Conclude now) |
| Alternative solutions | Alternative risk levels, ranked migration strategies, rejected options |
| Level of assurance | MYCIN CFs, user confidence per answer, Mosca exposure probability |
| Recommendations, not exact answers | Prioritised action plan |
| Heuristics & experience | e.g. *"unknown inventory ⇒ no inventory"*, *"vendor timelines are optimistic"* |
| Explainability | **WHY** (rule being pursued), **HOW** (rules + CF arithmetic), **WHY NOT**, full trace |
| Conflict resolution | 5 strategies; change it in the sidebar and watch the question and advice order change |
| Backward chaining | Goal facts + `Need` rules: a question is asked only if an active rule needs it |
| Forward chaining | Findings → risk level → recommendations & strategies (Experta agenda) |
| Shell / KB separation | Edit rules in the Knowledge Base tab and the engine reasons differently, with no code change |
| Analysis **and** synthesis | Diagnosis = analysis (MOLE, cover-and-differentiate); strategy choice = synthesis (SALT, **propose-and-revise**) |
| Propose-and-revise | Rules propose a strategy, design constraints verify it, the user can reject it and the ES revises (Design Advisor) |
| Bayes' theorem | Second-opinion panel: P(H\\|e) updated answer by answer, shown next to the MYCIN CF |
| Knowledge representation | Rules (executed), plus a semantic-network and frame view of the same knowledge |
| UI for several users | IT officer (consultation) and knowledge engineer (rule editor, feedback log) roles; web and CLI |
| Feedback | Ratings, comments and rejected strategies are logged for the knowledge engineer |
| Client/server | Browser UI (client); inference engine + KB on the Python server (Streamlit) |
""")
    st.subheader("Problem-solving methods (generic approaches)")
    st.markdown("""
| Lecture concept | Where it appears |
|---|---|
| Generic task: **hypothesizing / abduction** | Backward chaining sets goals (hypotheses) and asks only for evidence that can confirm them |
| Generic task: **classification** | Findings → risk level (CRITICAL / HIGH / MEDIUM / LOW) |
| Generic task: **synthesis** | Building a migration plan: actions + a verified strategy |
| Role-limiting method: **cover-and-differentiate** (MOLE) | Each finding is *covered* by positive rules and *differentiated* by negative rules |
| Role-limiting method: **propose-and-revise** (SALT) | Strategy proposal → verify constraints → revise / relax |
| PVCM (Propose, Verify, Critique, Modify) | Propose strategy · verify design constraints · user critique (reject + reason) · modify (next candidate) |
| KADS 4 layers | docs/knowledge_model.md: domain (class diagram), inference structure, task structure, strategy |
""")
    st.subheader("Certainty-factor calculus (MYCIN)")
    st.latex(r"CF_{rule} = CF_{expert} \times \min(CF_{premise_1},\dots,CF_{premise_n})")
    st.latex(r"CF(a,b)=\begin{cases}a+b(1-a) & a,b\ge 0\\ a+b(1+a) & a,b<0\\ \dfrac{a+b}{1-\min(|a|,|b|)} & \text{otherwise}\end{cases}")
    st.subheader("Bayes' theorem (comparison panel)")
    st.latex(r"P(H\mid e)=\frac{P(e\mid H)\,P(H)}{P(e)},\qquad P(e)=P(e\mid H)P(H)+P(e\mid\neg H)P(\neg H)")
    st.subheader("Mosca's theorem")
    st.markdown("If **x** (years the data must stay secret) + **y** (years to migrate) > **z** (years until a "
                "cryptographically relevant quantum computer), data encrypted today will be exposed. "
                "This is why *harvest-now-decrypt-later* is a risk **today**.")
