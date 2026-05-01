# 🚁 Self-Tuning 2D Drone — PID + Genetic Algorithm

A real-time Pygame simulation where 30 drones simultaneously learn to fly from a start position to a target by evolving their **PID controller gains** using a **Genetic Algorithm (GA)**. Essentially, it's teaching a swarm of drones not to wobble like a toddler on skates through the power of evolution.

---

## How It Works

The simulation operates in a cycle: a high-speed "headless" evaluation to determine fitness, followed by a visual "swarm" simulation where you can watch the drones (and their failures) in real-time.

```mermaid
graph TD
    Start((Start Generation)) --> Headless[Headless Fitness Eval<br/>'Fast-forward' 30 Drones]
    Headless --> GA[Genetic Algorithm Engine]
    
    subgraph GA_Ops [Evolutionary Steps]
        GA --> Selection[Tournament Selection]
        Selection --> Cross[Crossover]
        Cross --> Mutate[Mutation]
        Mutate --> Elite[Apply Elitism]
    end
    
    Elite --> Live[Live Swarm Render<br/>Pygame Visualization]
    Live --> Settle{Best Drone Settled?}
    Settle -- No --> Timeout{Timeout reached?}
    Timeout -- No --> Live
    Settle -- Yes --> Log[Save best_pid.json & Logs]
    Timeout -- Yes --> Log
    Log --> Start
```

### PID Control Logic
Each drone processes its own $x$ and $y$ coordinates independently using two PID controllers. The genes in the GA represent the $K_p, K_i, \text{and } K_d$ constants for these axes.

```mermaid
graph LR
    subgraph Controller [PID Controller]
        E[Error Calculation] --> P[Proportional]
        E --> I[Integral]
        E --> D[Derivative]
        
        P -- "Kp_x/y" --> Sum((+))
        I -- "Ki_x/y" --> Sum
        D -- "Kd_x/y" --> Sum
    end
    
    Target((Target Pos)) --> E
    Current((Current Pos)) -- Feedback --o E
    
    Sum --> Clamping[MAX_ACCEL Clamp]
    Clamping --> Physics[Physics Engine<br/>Damping + Velocity]
    Physics --> Current
```

---

## Fitness Function

The "fitness" is actually a penalty score (lower is better). We calculate the total penalty $F$ using weighted terms for various undesirable behaviors:

$$F = (d \cdot W_{dist}) + (t \cdot W_{time}) + (osc \cdot W_{osc}) + (over \cdot W_{over}) + (eff \cdot W_{eff})$$

| Term                        | What it measures                                                       |
| :-------------------------- | :--------------------------------------------------------------------- |
| **Distance** ($d$)          | Final distance to target when time runs out.                           |
| **Time** ($t$)              | Time to reach & settle (2× penalty if never settled).                  |
| **Oscillation** ($osc$)     | Count of velocity sign flips (wobble).                                 |
| **Overshoot** ($over$)      | Distance flown past the target along the flight axis.                  |
| **Path efficiency** ($eff$) | `path_length / displacement` — penalizes wandering vs flying straight. |

```mermaid
graph TD
    Input[Drone Performance Data] --> D[Distance Penalty]
    Input --> T[Time/Settle Penalty]
    Input --> O[Oscillation Penalty]
    Input --> OS[Overshoot Penalty]
    Input --> EF[Path Efficiency Penalty]

    D -- "x W_DISTANCE" --> Total
    T -- "x W_TIME" --> Total
    O -- "x W_OSCILLATION" --> Total
    OS -- "x W_OVERSHOOT" --> Total
    EF -- "x W_EFFICIENCY" --> Total

    Total{Weighted Sum} --> Rank[Lower Score = Higher Rank]
```

### Settle Condition
The drone must hold position inside `TARGET_RADIUS` with speed below `SETTLE_SPEED` for `SETTLE_TICKS` consecutive ticks (~1 second). A green arc fills around the target as it settles.

---

## Setup

Requires Python ≥ 3.10 and [uv](https://github.com/astral-sh/uv).

```bash
git clone <repo>
cd drone-pid-ga
uv sync
uv run python -m drone_pid_ga
```

---

## Controls

| Key       | Action                         |
| :-------- | :----------------------------- |
| **SPACE** | Pause / Resume                 |
| **R**     | Reset — new random population  |
| **N**     | Skip to next generation        |
| **D**     | Toggle debug overlay           |
| **T**     | Toggle trail rendering         |
| **V**     | Cycle sim speed: 1× → 5× → 20× |

---

## Tuning — `config.py`

### GA Parameters
| Parameter       | Default | Effect                              |
| :-------------- | :------ | :---------------------------------- |
| `POP_SIZE`      | 30      | Drones per generation               |
| `MUTATION_RATE` | 0.15    | Per-gene mutation probability       |
| `ELITISM_COUNT` | 4       | Top individuals preserved unchanged |

### Simulation & Physics
| Parameter   | Default   | Meaning                   |
| :---------- | :-------- | :------------------------ |
| `DT`        | 0.05 s    | Physics timestep          |
| `MAX_ACCEL` | 300 px/s² | PID output clamp          |
| `DAMPING`   | 0.98      | Velocity damping per tick |

---

## Output files

* **`best_pid.json`**: Written after each generation when a new all-time best is found.
* **`logs/gen_NNNN.jsonl`**: One JSON line per drone per generation, sorted best → worst.

---

## Visual Guide

* **Gold drone + ring**: Best drone of the current generation.
* **Dim blue drones**: Rest of the population (darker = lower rank).
* **Green arc on target**: Visual representation of the "settle" timer.
* **Top-right chart**: History of the best fitness score per generation.

---

## Planned / Stretch Goals

- [ ] Obstacles & collision avoidance
- [ ] Moving target (tracking)
- [ ] Gravity / Wind / environmental noise
- [ ] Export fitness graphs (matplotlib)
- [ ] Web version via Pyodide