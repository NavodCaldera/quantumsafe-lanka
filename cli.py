"""QuantumSafe Lanka: terminal interface (backup for the live demo).

Usage:
    python cli.py                      interactive consultation
    python cli.py --case bank          replay a demo persona
    python cli.py --strategy cheapest_first --goal HNDL
At any question type:  number = answer | ? = WHY | u = I don't know | s = skip | f = conclude now | b = undo
"""
from __future__ import annotations

import argparse
import sys

from advisor import Consultation, load_kb
from advisor.demo import answer_from_case, load_cases
from advisor.explain import how
from advisor.report import markdown_report
from advisor.strategies import STRATEGIES


def ask(c: Consultation, q: dict) -> None:
    qq = q["question"]
    opts = list(qq["options"])
    print(f"\n[{q['phase']} · rule {q['rule']} · {q['candidates']} rules in conflict set]")
    print(qq["text"])
    for i, o in enumerate(opts, 1):
        print(f"  {i}. {qq['options'][o]}")
    extra = ["?=why", "f=conclude now", "b=undo"]
    if qq.get("unknown"):
        extra.insert(1, "u=I don't know")
    if qq.get("skippable"):
        extra.insert(2, "s=skip")
    while True:
        s = input(f"  answer ({', '.join(extra)}): ").strip().lower()
        if s == "?":
            print("\n" + q["why"].replace("**", "") + "\n")
        elif s == "u" and qq.get("unknown"):
            u = c.answer_unknown(q["attr"])
            print(f"  → assumed {qq['options'][u['value']]} (CF {u['cf']}): {u['reason']}")
            return
        elif s == "s" and qq.get("skippable"):
            c.skip(q["attr"])
            return
        elif s == "f":
            c.finish_now()
            return
        elif s == "b":
            c.undo()
            return
        elif s.isdigit() and 1 <= int(s) <= len(opts):
            conf = input("  how sure? (enter=certain, 2=fairly sure, 3=guessing): ").strip()
            c.answer(q["attr"], opts[int(s) - 1], {"2": 0.8, "3": 0.5}.get(conf, 1.0))
            return
        else:
            print("  invalid input")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--case", help="replay a demo case id (bank, land, hospital, sme, legacy)")
    ap.add_argument("--strategy", default="severity_first", choices=list(STRATEGIES))
    ap.add_argument("--goal", default=None, help="single hypothesis to pursue, e.g. HNDL")
    args = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    kb = load_kb()
    c = Consultation(kb, goals=[args.goal] if args.goal else None, strategy=args.strategy)
    print("QuantumSafe Lanka: Post-Quantum Cryptography Readiness Expert System")
    print(f"Conflict resolution: {STRATEGIES[args.strategy].label}")
    case = None
    if args.case:
        case = next(x for x in load_cases(kb) if x["id"] == args.case)
        print(f"Replaying case: {case['title']}")
    while (q := c.next_question()):
        if case:
            v = answer_from_case(c, q["attr"], case["answers"])
            print(f"  [{q['phase']:9}] rule {q['rule']:5} asks {q['attr']:22} → {v}")
        else:
            ask(c, q)
    print("\n" + "=" * 70)
    print(markdown_report(c).replace("**", ""))
    print("\nHOW explanations:")
    for f in c.findings():
        if f["established"]:
            print("\n" + how(kb, f, c.answers).replace("**", ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
