# Knowledge Engineering & Knowledge-Level Model (KADS)

This document records how the expert's knowledge was acquired and modelled *before* coding
(Newell's knowledge level). It follows the four-layer KADS architecture from the lectures.

## 1. Knowledge acquisition

| Source | Knowledge obtained |
|---|---|
| NIST FIPS 203 / 204 / 205 (Aug 2024) | Quantum-safe replacements: ML-KEM (key establishment), ML-DSA and SLH-DSA (signatures) |
| NIST IR 8547 (draft) | RSA/ECC deprecation timeline, and why harvest-now-decrypt-later matters today |
| NIST SP 800-131A Rev.2 | Classically weak algorithms: RSA-1024, 3DES, SHA-1, MD5 |
| NIST SP 800-208 | Stateful hash-based signatures (LMS/XMSS) for firmware |
| NIST SP 1800-38 | Migration practice: the cryptographic inventory comes first |
| NSA CNSA 2.0 | AES-256 / SHA-384 for long-lived secrets (Grover margin) |
| Mosca (2018), *Cybersecurity in an era with quantum computers* | The x + y > z decision rule |
| CBSL technology-risk direction for licensed banks; PDPA No. 9 of 2022 | Local regulatory context |
| Expert heuristics (interview style) | "No inventory if nobody knows", "vendor timelines are optimistic", "public-sector procurement is slow" |

Method: following MOLE's **cover-and-differentiate** approach, we listed the *complaints*
(quantum threats = hypotheses). For each one we collected the *symptoms* that cover it, then the
*differentiating* knowledge that rules it in or out (positive and negative CF rules).

## 2. Domain layer: concepts and relations

```mermaid
classDiagram
  class Organisation { sector; budget; crypto_inventory }
  class System { system_type; internet_exposed; vendor_controlled; crypto_agility; migration_years }
  class Data { data_sensitivity; secrecy_years }
  class Cryptography { public_key_algo; symmetric_algo; hash_algo; long_lived_signatures }
  class Threat { HNDL; SIGFORGE; GROVER; CLASSICAL; MOSCA; AGILITY_GAP }
  class Recommendation { priority; cost; effort }
  class MigrationStrategy { pros; cons }
  Organisation "1" --> "*" System : owns
  System "1" --> "*" Data : processes
  System "1" --> "1..*" Cryptography : protected by
  Cryptography --> Threat : exposed to
  Data --> Threat : determines impact
  Threat --> Recommendation : mitigated by
  Threat --> MigrationStrategy : addressed by
```

The 14 attributes in `kb/questions.json` are the domain layer's observable properties. The 6
hypotheses in `kb/diagnostic_kb.json` are the threat concepts.

## 3. Inference layer: inference structure (input → function → output)

```mermaid
flowchart LR
  A[System profile<br/>observables] -->|abstract| B[Crypto & data<br/>characteristics]
  B -->|match / cover| C[Threat hypotheses<br/>with CFs]
  C -->|differentiate<br/>MYCIN combination| D[Established<br/>findings]
  D -->|classify| E[Overall risk level<br/>+ alternatives]
  D --> F[Recommendations]
  E -->|select| F
  E -->|select| G[Migration strategies<br/>best + alternatives]
  A -.->|x, y| M[Mosca x+y>z<br/>exposure probability]
```

## 4. Task layer: task structure

```mermaid
stateDiagram-v2
  [*] --> SelectGoal: user chooses goal (full / one threat)
  SelectGoal --> Diagnose
  state Diagnose {
    [*] --> FormConflictSet
    FormConflictSet --> Resolve: rank pending rules (strategy)
    Resolve --> Ask: top rule needs an unknown attribute
    Ask --> FormConflictSet: answer / assume / ignore
    FormConflictSet --> [*]: no pending rules
  }
  Diagnose --> RateRisk: forward chaining, risk stage
  RateRisk --> GatherAdviceData: advisory rules need data
  GatherAdviceData --> RateRisk
  RateRisk --> Advise: forward chaining, advice stage
  Advise --> Explain: WHY / HOW / WHY-NOT, report
  Explain --> [*]
```

| Task | Method | Implemented in |
|---|---|---|
| Diagnose quantum threats | Goal-driven (backward) chaining, cover-and-differentiate | `shell_builder.build_diagnostic_engine` |
| Handle missing information | Ask / assume (default, lower CF) / ignore | `Consultation.answer_unknown`, `skip`, `finish_now` |
| Combine evidence | MYCIN certainty factors | `certainty.py` |
| Rate risk | Forward-chaining classification | advisory KB, stage `risk` |
| Advise | Forward chaining (data-driven, like XCON) | advisory KB, stage `advice` |
| Verify & revise design | Propose-and-revise (SALT): propose, check constraints, revise or relax | `revise.py`, `kb/revise_kb.json` |
| Explain | Trace and rule conditions | `explain.py` |

## 5. Strategic layer: control knowledge

* **Goal selection:** full assessment, or a single threat (focuses the interview).
* **Conflict resolution** (domain-independent problem-solving knowledge, `strategies.py`):
  critical-first, most-common-first, simplest-first, strongest-evidence-first, cheapest-first.
  The strategy decides which rule to pursue (and therefore which question to ask), and the firing
  order on the Experta agenda (and therefore the order of the recommendations).
* **Primary-risk heuristic:** report the most severe risk level that is *probable* (CF ≥ 0.5),
  otherwise the most certain one. The others are reported as alternatives.
* **Thresholds:** a hypothesis is established at CF ≥ 0.2 (the MYCIN convention).
* **Constraint priority:** when design constraints conflict, the lowest-priority soft constraint is
  relaxed first (budget 1 < signatures 2 < Mosca deadline 3 < "do something" 4); a user's rejection
  (priority 10) is never relaxed.

## 6. Philosophy of ES applied

| Domain-specific knowledge (KB, JSON) | Problem-solving knowledge (engine, Python) |
|---|---|
| Questions, options, conservative defaults | Goal-driven and data-driven chaining |
| 35 diagnostic rules, 39 advisory rules | Conflict-resolution strategies |
| Recommendations, strategies, Mosca curve | CF calculus, assumption handling, explanations |

The same engine could advise on a completely different domain (e.g. paddy-disease diagnosis)
by swapping the `kb/` folder. This is the reusability and portability benefit the lecture attributes to
the ES philosophy.


## 7. Generic approaches and role-limiting methods

| Generic approach (lecture) | How the system is modelled with it |
|---|---|
| **Generic Tasks** (Chandrasekaran) | *Hypothesizing / abduction*: goal-driven diagnosis tries to confirm each threat hypothesis and asks only for evidence that can confirm it. *Classification*: findings → risk level. *Synthesis*: action plan + migration strategy. |
| **PVCM** (Propose, Verify, Critique, Modify) | Propose a strategy (advisory rules) → Verify against design constraints → Critique by the user (reject with a reason) → Modify (next candidate, or relax a constraint). |
| **Role-limiting methods** (McDermott) | Analysis uses **cover-and-differentiate** (MOLE): positive rules cover a symptom with an explanation, negative rules differentiate. Synthesis uses **propose-and-revise** (SALT). |
| **Component of Expertise** (Steels) | Task identification (diagnose, rate, advise, design) → methods per task (above) → decomposition into the task structure of section 4. |
| **KADS** | Sections 2 to 5 of this document. |

## 8. Reasoning under uncertainty: why CFs, and the Bayes comparison

The lecture lists three techniques: probability theory (Bayes), fuzzy logic and MYCIN calculus.
The system reasons with **MYCIN certainty factors** because an expert can state "this evidence makes
harvest-now-decrypt-later quite likely (0.8)" but cannot supply P(H), P(e|H) and P(e|¬H) for Sri Lankan
systems. There is no survey data to estimate them.

To show the difference, `advisor/bayes.py` applies **Bayes' theorem** to the same answers with the
illustrative probabilities in `kb/bayes.json`:

P(e) = P(e|H)·P(H) + P(e|¬H)·P(¬H)  and  P(H|e) = P(e|H)·P(H) / P(e), applied one answer at a time.

Example: with P(HNDL) = 0.30, P(internet-exposed | HNDL) = 0.85 and P(internet-exposed | ¬HNDL) = 0.45,
P(HNDL | internet-exposed) = 0.255 / 0.57 = 0.45. Both methods point the same way for every demo persona
(tested in `tests/test_revise_bayes.py`). Fuzzy logic is not used: our answers are categorical options,
not vague quantities.

## 9. Knowledge representation

Rules are the executed representation (simple, modular, easy to change, and they support FC/BC and
uncertainty). The Knowledge Base tab also shows the same knowledge as a **semantic network**
(attribute → raises/lowers → hypothesis → leads to → risk / recommendation / strategy) and each
hypothesis as a **frame** (slots: is_a, severity, evidence_from, concluded_by, leads_to, bayes_prior).

## 10. Deployment: client/server and users

Streamlit splits the system into a **browser client** (UI) and a **Python server** (inference engine,
knowledge base, working memory, feedback log), which is the "UI client, IE + KB on one server"
option in the lecture. Two user roles: the **IT officer** runs consultations; the **knowledge engineer**
also edits rules and reads the feedback log used to refine the KB with the expert (MOLE step 2).
