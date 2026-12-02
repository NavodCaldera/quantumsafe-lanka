"""Mosca's theorem: if x + y > z, data protected today is exposed.

x = years the data must remain secret (shelf-life)
y = years needed to migrate to quantum-safe cryptography
z = years until a cryptographically relevant quantum computer (CRQC) exists

z is uncertain, so we also estimate P(z < x + y) from the (illustrative, editable) CRQC
arrival curve in kb/mosca.json: a probabilistic view of uncertainty alongside the CFs.
"""
from __future__ import annotations


def _interp(curve: list, t: float) -> float:
    pts = sorted(curve)
    if t <= pts[0][0]:
        return pts[0][1]
    for (t0, p0), (t1, p1) in zip(pts, pts[1:]):
        if t <= t1:
            return p0 + (p1 - p0) * (t - t0) / (t1 - t0)
    return pts[-1][1]


def assess(mosca_kb: dict, secrecy: str | None, migration: str | None) -> dict | None:
    if not mosca_kb or secrecy is None or migration is None:
        return None
    xs, ys = mosca_kb["secrecy_years_midpoint"], mosca_kb["migration_years_midpoint"]
    if secrecy not in xs or migration not in ys:
        return None
    x, y = xs[secrecy], ys[migration]
    horizon = x + y
    scenarios = {
        name: {"z": z, "exposed": horizon > z, "margin": round(z - horizon, 1)}
        for name, z in mosca_kb["z_scenarios"].items()
    }
    p = _interp(mosca_kb["crqc_cumulative_probability"], horizon)
    return {"x": x, "y": y, "x_plus_y": horizon, "scenarios": scenarios,
            "p_exposed": round(p, 3)}
