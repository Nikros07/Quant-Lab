"""Genetischer Algorithmus über ein diskretes Parameter-Raster (deterministisch über den Seed).

Gedacht für Walk-forward: die Fitness-Funktion sieht nur das Trainingsfenster. Jede ausgewertete Kombination
wird protokolliert (`history`), damit die Versuchszahl für Deflated Sharpe/PBO ehrlich gezählt werden kann.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Hashable, Mapping, Sequence

import numpy as np


@dataclass
class GAResult:
    best: tuple
    best_fitness: float
    history: dict          # Genom (Tupel von Indizes) -> Fitness
    generations: list      # beste Fitness je Generation


def run_ga(grid: Mapping[str, Sequence], fitness: Callable[[dict], float], *, pop: int = 40, gens: int = 25,
           seed: int = 0, tournament: int = 3, p_mut: float = 0.15, elite: int = 2,
           fixed: Mapping[str, object] | None = None) -> GAResult:
    """Maximiert `fitness(params_dict)`. Gene mit Wert in `fixed` werden nicht variiert.

    Genome sind Index-Tupel ins Raster; gleiche Genome werden nur einmal ausgewertet (Cache).
    """
    if pop < 2 or gens < 1 or elite >= pop:
        raise ValueError("ungültige GA-Größen")
    fixed = dict(fixed or {})
    names = list(grid)
    sizes = [len(grid[g]) for g in names]
    fixed_idx = {g: list(grid[g]).index(v) for g, v in fixed.items()}
    rng = np.random.default_rng(seed)
    cache: dict[tuple, float] = {}

    def decode(gen: tuple) -> dict:
        return {g: grid[g][i] for g, i in zip(names, gen)}

    def norm(gen) -> tuple:
        return tuple(fixed_idx.get(g, int(i)) for g, i in zip(names, gen))

    def fit(gen: tuple) -> float:
        if gen not in cache:
            v = float(fitness(decode(gen)))
            cache[gen] = v if np.isfinite(v) else -np.inf
        return cache[gen]

    popl = [norm([rng.integers(s) for s in sizes]) for _ in range(pop)]
    best_hist = []
    for _ in range(gens):
        scores = np.array([fit(g) for g in popl])
        order = np.argsort(-scores, kind="stable")
        best_hist.append(float(scores[order[0]]))
        nxt = [popl[i] for i in order[:elite]]
        while len(nxt) < pop:
            def pick():
                c = rng.integers(len(popl), size=tournament)
                return popl[c[np.argmax(scores[c])]]
            a, b = pick(), pick()
            child = [a[j] if rng.random() < 0.5 else b[j] for j in range(len(names))]
            for j, s in enumerate(sizes):
                if rng.random() < p_mut:
                    step = 1 if rng.random() < 0.5 else -1
                    child[j] = int(np.clip(child[j] + step if rng.random() < 0.7 else rng.integers(s), 0, s - 1))
            nxt.append(norm(child))
        popl = nxt
    scores = np.array([fit(g) for g in popl])
    best = max(cache, key=lambda g: (cache[g], g))
    return GAResult(best=best, best_fitness=cache[best], history=dict(cache), generations=best_hist)


def decode(grid: Mapping[str, Sequence], gen: tuple) -> dict:
    return {g: grid[g][i] for g, i in zip(list(grid), gen)}
