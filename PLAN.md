# QuantumSafe Lanka — Post-Quantum Cryptography Readiness Advisor
### CM3610 Expert Systems assignment — project plan

## 1. The assignment (from the lecture notes)
> Search for several ES shells, download an Expert System Shell, study how to build an ES.
> Build an expert system concerning the **local context** and do a **demonstration**.
> - More marks for the choice of a good local application.
> - It should demonstrate the **essential characteristics of an ES**.

## 2. The application
**Problem (local):** Sri Lankan banks, government institutions, hospitals, telcos and SMEs protect
data with RSA/ECC. A future quantum computer running Shor's algorithm breaks these. Attackers can
*harvest encrypted traffic now and decrypt it later*. Data that must stay secret for 10–25+ years
(land deeds, medical records, NIC data, banking records) is already at risk. Organisations in
Sri Lanka rarely have a post-quantum cryptography expert, the expertise is scarce and expensive,
and regulators (CBSL technology-risk direction, PDPA No. 9 of 2022) expect sound security.

**Solution:** an expert system that interviews an IT officer about **one system** (e.g. an
internet banking portal or a land-registry archive). It then:
1. diagnoses quantum-related threats (with certainty factors),
2. rates the overall quantum risk (Critical/High/Medium/Low, with alternatives),
3. recommends ranked actions,
4. proposes alternative migration strategies,
5. explains every conclusion (WHY / HOW / WHY-NOT) and Mosca's x + y > z timeline.

## 3. Mapping to the "essential characteristics" (lecture slides)
| Lecture characteristic | Where it appears |
|---|---|
| Narrow domain | Only quantum-risk assessment of cryptography in one system |
| Dominates in asking questions | Guided interview, one question at a time |
| Incomplete info: ask / assume / ignore | Ask the question; "I don't know" → assume a conservative default at lower CF; "Skip" / "Finish now" → ignore |
| Alternative solutions | Alternative risk levels, ranked migration strategies, "next alternative" |
| Level of assurance (uncertainty) | MYCIN certainty factors (rule CF × min premise CF, MYCIN combination) + user confidence per answer + Mosca exposure probability |
| Recommendations, not exact answers | Prioritised action plan |
| Heuristics & experience over theory | Expert heuristics, e.g. "no inventory ⇒ assume no agility", "vendor estimates are optimistic" |
| Explainability | WHY (current rule being tried), HOW (rules fired + CF arithmetic), WHY-NOT (failed condition) |
| Conflict set + conflict resolution | Live conflict-set table; 4 selectable strategies (severity-first, most-common-first, simplest-first, cheapest-first) |
| Backward chaining (MYCIN) | Goal-driven diagnosis: only questions needed by rules for the current goal are asked |
| Forward chaining (XCON) | Data-driven risk rating → recommendations → strategies |
| Architecture UI / IE / KB | Streamlit UI · Experta inference engine · JSON knowledge base (separate files) |
| ES philosophy: domain vs problem-solving knowledge | KB (JSON, domain) is separate from the engine (strategies, chaining, CF calculus) |
| Shell = IE + UI + empty KB | Knowledge-acquisition page lets an expert add or edit rules with no code change |
| Knowledge engineering (KADS) | Domain, inference, task and strategic layer models in `docs/knowledge_model.md` |

## 4. Technology
- **Shell:** Experta 1.9.4 (a CLIPS-style Rete engine for Python). Its rules are *generated* from
  JSON at runtime. It works on Python 3.12 once the old `frozendict`/`schema` version pins are
  bypassed (seniors hit exactly this problem with Pyke and Experta).
- **UI:** Streamlit (web interface), plus a CLI fallback for the demo.
- **Tests:** pytest scenario tests (5 local personas).

## 5. Work breakdown
| # | Phase | Output |
|---|---|---|
| 1 | Knowledge acquisition | Sources: NIST FIPS 203/204/205, NIST IR 8547, SP 800-208, Mosca's theorem, CBSL direction, PDPA |
| 2 | Knowledge modelling (KADS) | `docs/knowledge_model.md` |
| 3 | KB encoding | `kb/*.json`: 14 questions, 6 hypotheses, ~33 diagnostic rules, ~40 advisory rules, 5 strategies |
| 4 | Inference engine | `advisor/`: rule generator, goal-driven chaining, forward chaining, CF calculus, strategies, explanations |
| 5 | UI | `app.py`: Consultation, Knowledge Base editor, How-it-works pages |
| 6 | Testing | `tests/`: unit tests + 5 local scenarios |
| 7 | Documentation | README, shell comparison, demo script, test cases |
| 8 | Presentation | Slide deck + scripted live demo |

## 6. Demo scenarios (local personas)
1. Licensed commercial bank: internet banking portal → **Critical**
2. Land Registry: digitised deeds archive (signatures valid for decades) → **Critical** (signature forgery)
3. Private hospital: patient records DB, many "I don't know" answers → **High** (shows assumptions)
4. Colombo SME e-commerce shop, short-lived data → **Low/Medium** (shows "monitor" strategy)
5. Legacy system still on RSA-1024 / 3DES → **Critical**, classical fix first

## 7. Risks
- Experta is unmaintained → pinned and tested on 3.12, with a CLI fallback.
- Live-demo failure → scripted demo, plus a backup screen recording (record it yourself).
- Questions about rule validity → every rule carries a rationale and a source.
