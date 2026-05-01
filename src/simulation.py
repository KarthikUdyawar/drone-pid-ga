"""Core simulation — headless eval + multi-drone live swarm."""

from __future__ import annotations
import numpy as np
from typing import List, Tuple
from dataclasses import dataclass

from . import config as cfg
from .drone import Drone
from .pid import PIDController
from .genetic import Individual, Genome, genome_to_pid_params


# ── helpers ───────────────────────────────────────────────────────────────────


def _make_drone(genome: Genome, start: Tuple[float, float]) -> Drone:
    p = genome_to_pid_params(genome)
    return Drone(
        x=start[0],
        y=start[1],
        pid_x=PIDController(p["x"]["kp"], p["x"]["ki"], p["x"]["kd"], -1.0, 1.0),
        pid_y=PIDController(p["y"]["kp"], p["y"]["ki"], p["y"]["kd"], -1.0, 1.0),
    )


# ── headless fitness eval ─────────────────────────────────────────────────────


def evaluate(
    individual: Individual,
    start: Tuple[float, float] = cfg.START_POS,
    target: Tuple[float, float] = cfg.TARGET_POS,
) -> float:
    drone = _make_drone(individual.genome, start)
    tx, ty = target
    sx, sy = start

    while drone.time < cfg.MAX_SIM_TIME and not drone.reached:
        drone.update(tx, ty, cfg.DT)

    dist_final = ((tx - drone.x) ** 2 + (ty - drone.y) ** 2) ** 0.5

    overshoot = 0.0
    path_length = 0.0  # total metres actually travelled

    if len(drone.trail) > 2:
        pts = np.array(drone.trail)
        line_dir = np.array([tx - sx, ty - sy])
        line_len = np.linalg.norm(line_dir) + 1e-9
        line_unit = line_dir / line_len
        projections = (pts - np.array([sx, sy])) @ line_unit
        overshoot = float(max(0.0, projections.max() - line_len))

        # total path length = sum of step distances
        diffs = np.diff(pts, axis=0)
        path_length = float(np.linalg.norm(diffs, axis=1).sum())

    displacement = ((tx - sx) ** 2 + (ty - sy) ** 2) ** 0.5

    # path_efficiency: how much extra distance was wasted vs straight line.
    # ratio = path_length / displacement  (ideal = 1.0, worse > 1.0)
    # penalty = 0 when ratio <= 1, grows linearly above that.
    efficiency_ratio = path_length / (displacement + 1e-9)
    efficiency_penalty = max(0.0, efficiency_ratio - 1.0) * displacement

    time_penalty = drone.time * (1.0 if drone.reached else 2.0)

    return (
        cfg.W_DISTANCE * dist_final
        + cfg.W_TIME * time_penalty
        + cfg.W_OSCILLATION * drone._oscillation_count
        + cfg.W_OVERSHOOT * overshoot
        + cfg.W_EFFICIENCY * efficiency_penalty
    )


def evaluate_population(population, start=cfg.START_POS, target=cfg.TARGET_POS):
    for ind in population:
        ind.fitness = evaluate(ind, start, target)


# ── live multi-drone swarm ────────────────────────────────────────────────────


@dataclass
class DroneAgent:
    """One live drone + its individual metadata."""

    drone: Drone
    individual: Individual
    rank: int = 0  # rank within generation (0 = best)


class SwarmSimulation:
    """
    Runs ALL population drones simultaneously in real-time.
    Renderer queries this for positions, trails, best-drone highlight.
    """

    def __init__(
        self,
        start: Tuple[float, float] = cfg.START_POS,
        target: Tuple[float, float] = cfg.TARGET_POS,
    ):
        self.start = start
        self.target = target
        self.agents: List[DroneAgent] = []
        self.elapsed = 0.0
        self.done = False

    def load(self, population: list):
        """Spawn one drone per individual, ranked by fitness."""
        sorted_pop = sorted(population, key=lambda i: i.fitness)
        self.agents = [
            DroneAgent(
                drone=_make_drone(ind.genome, self.start),
                individual=ind,
                rank=rank,
            )
            for rank, ind in enumerate(sorted_pop)
        ]
        self.elapsed = 0.0
        self.done = False

    def step(self, dt: float = cfg.DT):
        if self.done:
            return
        tx, ty = self.target
        for agent in self.agents:
            agent.drone.update(tx, ty, dt)
        self.elapsed += dt
        # done when best drone settles OR time runs out
        if self.elapsed >= cfg.MAX_SIM_TIME or self.best_agent.drone.reached:
            self.done = True

    @property
    def best_agent(self) -> DroneAgent:
        return self.agents[0]  # rank 0 = lowest fitness = best

    @property
    def settle_progress(self) -> float:
        if not self.agents:
            return 0.0
        return min(1.0, self.best_agent.drone._settle_ticks / cfg.SETTLE_TICKS)

    @property
    def alive_count(self) -> int:
        return sum(1 for a in self.agents if not a.drone.reached)
