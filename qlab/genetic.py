"""Genetischer Algorithmus über ein diskretes Parameter-Raster (deterministisch über den Seed).

Gedacht für Walk-forward: die Fitness-Funktion sieht nur das Trainingsfenster. Jede ausgewertete Kombination
wird protokolliert (`history`), damit die Versuchszahl für Deflated Sharpe/PBO ehrlich gezählt werden kann.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Hashable, Mapping, Sequence
"""Genetischer Algorithmus für Strategie-Parameter (deterministisch, ohne Fremdpakete).

Herkunft der Idee: Fly-of-Wallstreet `fly/` (Zucht/Evolution) und der MT5-Tester ("genetische Optimierung").
Hier bewusst klein und prüfbar: Turnierauswahl, Blend-Crossover, Gauss-Mutation, Elitismus, fester Seed.

Wichtig für ehrliche Auswertung:
* Die Fitness darf nur Trainingsdaten sehen. Dieses Modul weiß nichts von Zeitfenstern; der Aufrufer
  übergibt eine Fitness-Funktion, die schon auf das Trainingsfenster beschränkt ist.
* Jedes verschieden bewertete Genom ist ein Versuch (Mehrfachtest). `GAResult.history` enthält alle,
  damit Deflated Sharpe die echte Versuchszahl bekommt.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Sequence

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
@dataclass(frozen=True)
class Gene:
    name: str
    kind: str          # "float", "int", "bool"
    lo: float = 0.0
    hi: float = 1.0

    def __post_init__(self):
        if self.kind not in ("float", "int", "bool"):
            raise ValueError(f"unbekannter Gen-Typ {self.kind!r}")
        if self.kind != "bool" and not self.hi > self.lo:
            raise ValueError(f"{self.name}: hi muss > lo sein")


@dataclass
class GAResult:
    best: dict
    best_fitness: float
    population: list[dict]           # Endpopulation, nach Fitness absteigend
    fitnesses: list[float]
    history: dict = field(default_factory=dict)   # Schlüssel (Tupel) -> Fitness, alle bewerteten Genome
    curve: list[float] = field(default_factory=list)  # beste Fitness je Generation

    @property
    def n_evaluated(self) -> int:
        return len(self.history)


def _clip_round(g: Gene, v: float):
    if g.kind == "bool":
        return int(bool(round(v)))
    v = float(min(max(v, g.lo), g.hi))
    if g.kind == "int":
        return int(round(v))
    return round(v, 3)


def _random(genes: Sequence[Gene], rng: np.random.Generator) -> dict:
    out = {}
    for g in genes:
        if g.kind == "bool":
            out[g.name] = int(rng.integers(0, 2))
        elif g.kind == "int":
            out[g.name] = int(rng.integers(int(g.lo), int(g.hi) + 1))
        else:
            out[g.name] = round(float(rng.uniform(g.lo, g.hi)), 3)
    return out


def key_of(genome: dict, genes: Sequence[Gene]) -> tuple:
    return tuple(genome[g.name] for g in genes)


def optimise(genes: Sequence[Gene], fitness: Callable[[dict], float], pop_size: int = 40,
             generations: int = 15, seed: int = 0, elite: int = 2, tournament: int = 3,
             p_mut: float = 0.2, sigma: float = 0.15, seeds: Sequence[dict] = ()) -> GAResult:
    """Maximiert `fitness`. Nicht endliche Fitness zählt als -inf. `seeds` = Startgenome (z. B. Standardwerte)."""
    if pop_size < 4 or elite >= pop_size or generations < 1:
        raise ValueError("pop_size >= 4, elite < pop_size, generations >= 1")
    rng = np.random.default_rng(seed)
    cache: dict = {}

    def fit(gm: dict) -> float:
        k = key_of(gm, genes)
        if k not in cache:
            v = float(fitness(dict(gm)))
            cache[k] = v if np.isfinite(v) else -np.inf
        return cache[k]

    pop = [dict(s) for s in seeds][:pop_size]
    for gm in pop:
        for g in genes:
            gm[g.name] = _clip_round(g, gm[g.name])
    while len(pop) < pop_size:
        pop.append(_random(genes, rng))
    curve = []
    for gen in range(generations + 1):
        f = np.array([fit(gm) for gm in pop])
        order = np.argsort(-f, kind="stable")
        pop = [pop[i] for i in order]
        f = f[order]
        curve.append(float(f[0]))
        if gen == generations:
            break
        nxt = [dict(gm) for gm in pop[:elite]]

        def pick() -> dict:
            ix = rng.integers(0, len(pop), size=tournament)
            return pop[int(ix[np.argmax(f[ix])])]

        while len(nxt) < pop_size:
            a, b = pick(), pick()
            child = {}
            for g in genes:
                va, vb = a[g.name], b[g.name]
                if g.kind == "float":
                    u = rng.uniform(-0.25, 1.25)       # BLX-0.25
                    v = va + u * (vb - va)
                    if rng.random() < p_mut:
                        v += rng.normal(0.0, sigma * (g.hi - g.lo))
                elif g.kind == "int":
                    v = va if rng.random() < 0.5 else vb
                    if rng.random() < p_mut:
                        v += int(rng.choice([-2, -1, 1, 2]))
                else:
                    v = va if rng.random() < 0.5 else vb
                    if rng.random() < p_mut:
                        v = 1 - int(v)
                child[g.name] = _clip_round(g, v)
            nxt.append(child)
        pop = nxt
    return GAResult(best=dict(pop[0]), best_fitness=float(f[0]), population=pop, fitnesses=[float(x) for x in f],
                    history=dict(cache), curve=curve)
