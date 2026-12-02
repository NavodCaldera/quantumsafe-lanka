# Live demonstration script (about 10 minutes)

Before the session: run `run_app.bat` (or `.venv\Scripts\streamlit run app.py`), open the browser
at http://localhost:8501, and keep a terminal ready with `python cli.py --case land` as a backup.
Record a screen video of this script the day before, in case the projector or laptop fails.

| # | Time | Do | Say (the ES characteristic shown) |
|---|---|---|---|
| 1 | 0:00 | Show the first screen | "The ES leads the interview: it **dominates in asking questions**. It asks about RSA first because of the **conflict set** on the right." |
| 2 | 0:40 | Answer *RSA-2048*, then *AES-128*, then *Yes* (Internet) | Point at the conflict set shrinking and the working memory growing |
| 3 | 1:30 | Open **WHY are you asking this?** | "**Explainability**: it shows the rule it is trying to prove, which conditions are already known, and the expert rationale and source." |
| 4 | 2:00 | Change the sidebar strategy to *Most common first* | "**Conflict resolution**: the same knowledge, a different priority order, so the next question changes (simple/critical/common first, as in the lectures)." |
| 5 | 2:40 | Click **I don't know** on a technical question | "**Incomplete information**, option 2: it *assumes* a conservative default with a lower CF. Option 3 is *Skip* (ignore), and option 1 is simply asking." |
| 6 | 3:20 | Pick the *bank* persona → **Run all** | Results page |
| 7 | 3:40 | Risk banner | "**Level of assurance**: CRITICAL with CF 0.89, and **alternative** assessments HIGH and MEDIUM. **Recommendations rather than exact answers**." |
| 8 | 4:20 | Expand **HOW? · HNDL** | "Rules H1 fired; CF 0.9 × min(premises); MYCIN combination arithmetic is shown." Then show **WHY NOT** for signature forgery |
| 9 | 5:00 | Mosca chart | "x + y = 21 years > z under every scenario. Harvest-now-decrypt-later is a risk *today* for a Sri Lankan bank." |
| 10 | 5:40 | Recommendations, then switch the strategy to *Cheapest first* | "**Forward chaining** produced the advice; the Experta agenda order (conflict resolution) changes the action order." |
| 11 | 6:20 | Migration strategies | "**Alternative solutions**: best is a PQC gateway (legacy vendor system); the alternative is hybrid; monitoring is rejected." |
| 12 | 6:50 | Goal = *Only: Harvest-now-decrypt-later*, answer *Already post-quantum* | "**Backward chaining**: the goal drives the questions. The HNDL rules failed at their first condition, so irrelevant questions are never asked." |
| 13 | 7:40 | Knowledge Base tab → Knowledge acquisition: add rule `H9`: IF sector = Telecom AND system_type = VPN THEN HNDL 0.5 → save | "**Shell**: new knowledge with no code change. The validator rejects inconsistent rules (try a blank value first)." |
| 14 | 8:40 | Persona *Land Registry* → Run all | "Local case: deeds must be verifiable for generations, so signature forgery makes it CRITICAL." |
| 15 | 9:20 | Persona *SME* → Run all | "LOW risk: the ES also knows when *not* to spend money." |
| 16 | 9:50 | Download the report | Close |

## Likely examiner questions

* **Why is this an expert system and not just a questionnaire?** There is an inference engine:
  conflict set → conflict resolution → rule firing with CF propagation. The question order is
  *derived*, not scripted. It handles unknowns, alternatives and explanations.
* **Why not ChatGPT?** Explainability (every conclusion traces to a rule and a source),
  consistency (the same answers always give the same advice), no hallucinated standards, it runs offline,
  and its knowledge is auditable by a regulator. (Lecture Exercise 1.)
* **Where did the rules come from?** NIST FIPS 203/204/205, SP 800-131A, SP 800-208, IR 8547,
  CNSA 2.0, Mosca's theorem, and local regulation (CBSL, PDPA). The rationale and source are stored in every rule.
* **Why MYCIN CFs and not Bayes?** Expert knowledge is heuristic; we do not have the joint
  probability tables Bayes needs. We *do* use a probability view for Mosca (P(CRQC before x+y)), and the
  results page has a Bayes' theorem panel on the same answers (illustrative priors) for comparison.
* **What is propose-and-revise here?** Strategy choice is a design task (SALT): the rules propose a
  strategy, design constraints (Mosca deadline, signatures, budget) verify it, and a violation or a user's
  rejection triggers a revision. Conflicting soft constraints are relaxed lowest priority first.
* **Backward vs forward chaining?** Diagnosis is goal-driven, like MYCIN (we hypothesise a threat and ask
  only what is needed). Advice is data-driven, like XCON (many possible actions from the established facts).
* **Is the CRQC timeline real?** It is an explicitly labelled, editable assumption (kb/mosca.json),
  which is exactly the kind of knowledge an expert would update.
* **Which local context?** Sri Lankan banks (CBSL), government archives (Land Registry, e-NIC),
  hospitals and SMEs under the PDPA; vendor-dependent core systems; scarce PQC expertise in Sri Lanka.
