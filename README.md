# 🛡️ QuantumSafe Lanka
### A Post-Quantum Cryptography Readiness Expert System for Sri Lankan organisations
*CM3610 Expert Systems · BSc (Hons) in AI · University of Moratuwa*

Quantum computers running Shor's algorithm will break RSA and ECC, the cryptography that protects
Sri Lankan online banking, LankaPay transactions, government e-services, land records and patient
data. Attackers can **record encrypted traffic today and decrypt it later**. Sri Lankan institutions
rarely have access to a post-quantum cryptography expert. QuantumSafe Lanka captures that expertise
as a rule-based expert system: it interviews an IT officer about one system and diagnoses its quantum
threats, rates the risk, recommends prioritised actions and proposes alternative migration strategies,
explaining every step.

## Quick start (Windows)
```bat
run_app.bat
```
or manually:
```bat
python -m venv .venv
.venv\Scripts\pip install experta==1.9.4 --no-deps
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\streamlit run app.py          REM web UI at http://localhost:8501
.venv\Scripts\python cli.py                 REM terminal version
.venv\Scripts\python cli.py --case land     REM replay a demo persona
.venv\Scripts\python -m pytest -q           REM 54 tests
```

## Architecture
```
 User ──► UI (app.py Streamlit / cli.py) ──► Inference engine (advisor/) ──► Knowledge base (kb/*.json)
              ▲  questions, WHY/HOW,             • Experta Rete shell (rules compiled from JSON)
              │  advice, report                  • goal-driven diagnosis + forward-chaining advice
              └──────────────────────────────────• conflict resolution · MYCIN CFs · explanations
                                                  • propose-and-revise (SALT) · Bayes comparison
 Client/server: the browser is the client (UI); the Python server runs the inference engine and holds the KB.
```
| Folder / file | Role |
|---|---|
| `kb/questions.json` | 14 askable attributes, with the conservative default to *assume* when the user doesn't know |
| `kb/diagnostic_kb.json` | 6 threat hypotheses, 35 goal-driven rules (CF, prior, rationale, source) |
| `kb/advisory_kb.json` | 39 forward-chaining rules: risk levels, 15 recommendations, 5 migration strategies |
| `kb/mosca.json` | Mosca x + y > z parameters and an (illustrative) CRQC arrival curve |
| `kb/revise_kb.json` | Propose-and-revise knowledge: strategy properties, 4 design constraints, rejection reasons |
| `kb/bayes.json` | Illustrative priors and likelihoods for the Bayes' theorem comparison (3 hypotheses) |
| `kb/demo_cases.json` | 5 local validation personas with the expert's expected conclusions |
| `advisor/shell_builder.py` | Compiles the JSON KB into Experta rules (Goal/Need facts give backward chaining) |
| `advisor/consultation.py` | The interview: conflict set → resolution → ask / assume / ignore → conclude |
| `advisor/strategies.py` | 5 conflict-resolution strategies (also used as the Experta agenda strategy) |
| `advisor/certainty.py` | MYCIN certainty-factor calculus |
| `advisor/explain.py` | WHY / HOW / WHY-NOT explanations |
| `advisor/revise.py` | Propose → verify → revise / relax for the migration strategy (SALT, Design Advisor) |
| `advisor/bayes.py` | Sequential Bayes update P(H\|e) shown next to the MYCIN CF |
| `advisor/feedback.py` | Feedback log (`data/feedback.jsonl`) for the knowledge engineer |
| `docs/` | KADS knowledge model, shell survey, demo script |

## Essential ES characteristics demonstrated
| Characteristic | Where |
|---|---|
| Narrow domain | Quantum risk of one system's cryptography |
| Dominates asking questions | The ES chooses every question from its conflict set |
| Incomplete information | Ask · **I don't know** → assume (lower CF) · **Skip** / **Conclude now** → ignore |
| Alternative solutions | Alternative risk levels; best and alternative migration strategies; rejected options |
| Level of assurance | MYCIN CFs, user confidence per answer, Mosca exposure probability |
| Recommendations, not exact answers | Prioritised action plan |
| Heuristics & experience | Expert heuristics stored in rules, each with rationale and source |
| Explainability | WHY, HOW (with CF arithmetic), WHY-NOT, full inference trace, report |
| Conflict set & resolution | Live conflict-set table; 5 switchable strategies |
| Backward + forward chaining | Goal-driven diagnosis (MYCIN-like) + data-driven advice (XCON-like) |
| Shell / knowledge acquisition | Rule editor with a consistency validator; no code changes needed |
| Analysis and synthesis | Diagnosis = analysis (MOLE cover-and-differentiate); strategy = synthesis (SALT propose-and-revise) |
| Propose-and-revise / PVCM | Rules propose a strategy → design constraints verify it → user critiques (reject + reason) → ES modifies; conflicting soft constraints are relaxed lowest priority first |
| Reasoning under uncertainty | MYCIN CFs (main), Bayes' theorem second opinion, Mosca probability curve |
| Knowledge representation | Rules (executed) + semantic-network and frame views of the same knowledge |
| UI for several users | IT officer (consultation) and knowledge engineer (rule editor, feedback log) roles; web UI + CLI |
| Feedback / refinement | Ratings, comments and rejected strategies logged for MOLE step 2 refinement |
| Client/server | Browser client; inference engine + KB on the Streamlit server |
| Generic tasks | Hypothesizing/abduction (goal-driven diagnosis), classification (risk level), synthesis (plan) |

## Local demo personas
| Persona | Expected | Why |
|---|---|---|
| Bank internet-banking portal | CRITICAL | Harvest-now-decrypt-later + Mosca violated + CBSL/PDPA |
| Land Registry deeds archive | CRITICAL | Signatures must outlive RSA; 30-year secrecy |
| Hospital records (many "don't know") | MEDIUM (alt. HIGH/CRITICAL) | Assumptions lower the certainty |
| Colombo SME shop | LOW | Short-lived data, modern agile stack |
| Legacy university system | CRITICAL | RSA-1024 / 3DES / SHA-1 are broken *today* |

> Decision support only. The CRQC timeline in `kb/mosca.json` is an explicitly illustrative assumption.
