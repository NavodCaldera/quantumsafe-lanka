# Expert System Shell survey (assignment step 1: "search for several ES shells")

| Shell | Language / platform | Reasoning | Status today | Verdict for this project |
|---|---|---|---|---|
| **CLIPS** (NASA, 1985) | C; Python via `clipspy` | Forward chaining, Rete; backward chaining via goal facts | Maintained, public domain | Strong option; the reference CLIPS-family shell |
| **Jess** (Sandia Labs) | Java | CLIPS-compatible Rete; backward chaining support | Largely inactive; licence required for commercial use | Java-only, hard to obtain |
| **Drools** (Red Hat / KIE) | Java | Rete/Phreak business-rules engine | Active, enterprise | Heavyweight for a classroom ES |
| **Pyke** | Python | Forward + backward chaining | Last release around 2010; does not work with modern Python 3 | Rejected (the senior hit this problem) |
| **Experta** (fork of PyKnow) | Python | CLIPS-style Rete, pluggable agenda strategy | Unmaintained, but works on Python 3.12 once its pins are lifted | **Chosen** |
| **SWI-Prolog** | Prolog | Native backward chaining (SLD resolution) | Active | Good for logic, weaker for a web UI |
| Flex / Leonardo / Crystal (lecture list) | Prolog / DOS-era tools | Rule-based shells | Historical / commercial | Not obtainable |

## Why Experta
1. **CLIPS-style rules in Python.** The UI, tests and knowledge base all live in one ecosystem.
2. **Pluggable agenda strategy.** We implement the lecture's conflict-resolution strategies
   *inside* the shell (`advisor/strategies.py` subclasses Experta's `Strategy`).
3. **Rete matching.** Efficient pattern matching over working memory, as in CLIPS.
4. **Rules can be generated at runtime.** We compile the JSON knowledge base into Experta rules, so the
   knowledge base can be edited without touching code (the shell concept: engine + UI + empty KB).

## Problems found and how we solved them (worth mentioning in the Q&A)
| Problem | Fix |
|---|---|
| `experta 1.9.4` pins `frozendict==1.2`, which crashes on Python ≥ 3.10 (`collections.Mapping`) | Install experta with `--no-deps`, then `frozendict 2.x` and `schema 0.7`. All 42 tests pass on Python 3.12 |
| Experta is forward-chaining only | Goal-driven (backward) chaining via `Goal` + generated `Need` rules: the standard CLIPS technique |
| Agenda removal silently fails when activations share equal keys (bisect neighbour check) | Strategy keys include the rule name, so every key is unique |
| The Rete matcher rebuilds `Rule` objects, dropping custom attributes | Conflict-resolution metadata is stored on the rule *function*; `update_wrapper` copies it to rebuilt rules |
