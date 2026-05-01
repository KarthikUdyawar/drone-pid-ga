"""Utility helpers — save/load best PID + generation logs."""

from __future__ import annotations
import json
from pathlib import Path
from datetime import datetime
import numpy as np

from .genetic import Genome

LABELS = ["Kp_x", "Ki_x", "Kd_x", "Kp_y", "Ki_y", "Kd_y"]
LOG_DIR = Path("logs")


def save_best(genome: Genome, fitness: float, path: str = "best_pid.json"):
    data = {"fitness": fitness, "genome": genome.tolist(), "labels": LABELS}
    Path(path).write_text(json.dumps(data, indent=2))
    print(f"[utils] saved best → {path}  fitness={fitness:.4f}")


def load_best(path: str = "best_pid.json") -> tuple[Genome, float] | None:
    p = Path(path)
    if not p.exists():
        return None
    data = json.loads(p.read_text())
    return np.array(data["genome"]), data["fitness"]


def log_generation(generation: int, population, best_fitness: float):
    """
    Append one JSON-lines entry per drone to logs/gen_<N>.jsonl
    Each line: { generation, rank, fitness, genome, labels, settled, timestamp }
    """
    LOG_DIR.mkdir(exist_ok=True)
    path = LOG_DIR / f"gen_{generation:04d}.jsonl"
    ts = datetime.utcnow().isoformat()

    sorted_pop = sorted(population, key=lambda i: i.fitness)
    lines = []
    for rank, ind in enumerate(sorted_pop):
        lines.append(
            json.dumps(
                {
                    "generation": generation,
                    "rank": rank,
                    "fitness": round(ind.fitness, 6),
                    "genome": [round(v, 6) for v in ind.genome.tolist()],
                    "labels": LABELS,
                    "best_of_run": bool(
                        rank == 0 and round(ind.fitness, 6) == round(best_fitness, 6)
                    ),
                    "timestamp_utc": ts,
                }
            )
        )

    path.write_text("\n".join(lines) + "\n")
    print(f"[log]  gen {generation:04d} → {path}  ({len(lines)} drones)")
