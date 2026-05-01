"""Genetic Algorithm for PID parameter optimisation."""

from __future__ import annotations
import numpy as np
from typing import List, Tuple
from dataclasses import dataclass

from . import config as cfg

# Genome: [Kp_x, Ki_x, Kd_x, Kp_y, Ki_y, Kd_y]
Genome = np.ndarray  # shape (GENOME_SIZE,)


@dataclass
class Individual:
    genome: Genome
    fitness: float = float("inf")  # lower = better


# ── bounds array built from config ───────────────────────────────────────────

_BOUNDS = np.array(
    [
        cfg.PID_BOUNDS["Kp"],
        cfg.PID_BOUNDS["Ki"],
        cfg.PID_BOUNDS["Kd"],
        cfg.PID_BOUNDS["Kp"],
        cfg.PID_BOUNDS["Ki"],
        cfg.PID_BOUNDS["Kd"],
    ],
    dtype=float,
)  # shape (GENOME_SIZE, 2)


def _clamp(genome: Genome) -> Genome:
    return np.clip(genome, _BOUNDS[:, 0], _BOUNDS[:, 1])


def random_genome() -> Genome:
    lo, hi = _BOUNDS[:, 0], _BOUNDS[:, 1]
    return lo + np.random.rand(cfg.GENOME_SIZE) * (hi - lo)


# ── population ops ────────────────────────────────────────────────────────────


def init_population(size: int) -> List[Individual]:
    return [Individual(genome=random_genome()) for _ in range(size)]


def tournament_select(population: List[Individual]) -> Individual:
    contestants = np.random.choice(population, cfg.TOURNAMENT_SIZE, replace=False) # type: ignore
    return min(contestants, key=lambda ind: ind.fitness)


def crossover(p1: Individual, p2: Individual) -> Tuple[Genome, Genome]:
    if np.random.rand() > cfg.CROSSOVER_RATE:
        return p1.genome.copy(), p2.genome.copy()
    point = np.random.randint(1, cfg.GENOME_SIZE)
    c1 = np.concatenate([p1.genome[:point], p2.genome[point:]])
    c2 = np.concatenate([p2.genome[:point], p1.genome[point:]])
    return _clamp(c1), _clamp(c2)


def mutate(genome: Genome) -> Genome:
    mask = np.random.rand(cfg.GENOME_SIZE) < cfg.MUTATION_RATE
    noise = np.random.randn(cfg.GENOME_SIZE) * cfg.MUTATION_SCALE
    return _clamp(genome + mask * noise)


def next_generation(population: List[Individual]) -> List[Individual]:
    population.sort(key=lambda ind: ind.fitness)
    elites = [
        Individual(genome=ind.genome.copy()) for ind in population[: cfg.ELITISM_COUNT]
    ]
    new_pop = elites[:]

    while len(new_pop) < cfg.POP_SIZE:
        p1 = tournament_select(population)
        p2 = tournament_select(population)
        g1, g2 = crossover(p1, p2)
        new_pop.append(Individual(genome=mutate(g1)))
        if len(new_pop) < cfg.POP_SIZE:
            new_pop.append(Individual(genome=mutate(g2)))

    return new_pop[: cfg.POP_SIZE]


def genome_to_pid_params(g: Genome) -> dict:
    return {
        "x": {"kp": g[0], "ki": g[1], "kd": g[2]},
        "y": {"kp": g[3], "ki": g[4], "kd": g[5]},
    }
