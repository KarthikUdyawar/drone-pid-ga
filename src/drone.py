"""Drone physics & state."""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Tuple
import numpy as np

from . import config as cfg
from .pid import PIDController


@dataclass
class Drone:
    x: float
    y: float
    vx: float = 0.0
    vy: float = 0.0

    # PID controllers injected at construction
    pid_x: PIDController = field(default_factory=lambda: PIDController(1, 0, 0))
    pid_y: PIDController = field(default_factory=lambda: PIDController(1, 0, 0))

    trail: List[Tuple[float, float]] = field(default_factory=list)
    reached: bool = False
    time: float = 0.0

    # settle tracking — must hold inside radius with low speed for N ticks
    _settle_ticks: int = 0

    # fitness tracking
    _oscillation_count: int = 0
    _prev_vx_sign: int = 0
    _prev_vy_sign: int = 0
    _max_dist_from_line: float = 0.0  # overshoot proxy

    def reset(self, x: float, y: float):
        self.x, self.y = x, y
        self.vx = self.vy = 0.0
        self.trail.clear()
        self.reached = False
        self.time = 0.0
        self._settle_ticks = 0
        self._oscillation_count = 0
        self._prev_vx_sign = 0
        self._prev_vy_sign = 0
        self._max_dist_from_line = 0.0
        self.pid_x.reset()
        self.pid_y.reset()

    def update(self, target_x: float, target_y: float, dt: float):
        if self.reached:
            return

        ex = target_x - self.x
        ey = target_y - self.y

        ax = self.pid_x.update(ex, dt) * cfg.MAX_ACCEL
        ay = self.pid_y.update(ey, dt) * cfg.MAX_ACCEL

        self.vx = np.clip(
            (self.vx + ax * dt) * cfg.DAMPING, -cfg.MAX_VELOCITY, cfg.MAX_VELOCITY
        )
        self.vy = np.clip(
            (self.vy + ay * dt) * cfg.DAMPING, -cfg.MAX_VELOCITY, cfg.MAX_VELOCITY
        )

        self.x += self.vx * dt
        self.y += self.vy * dt
        self.time += dt

        # oscillation count: velocity sign flip per axis
        cur_vx_sign = int(np.sign(self.vx))
        cur_vy_sign = int(np.sign(self.vy))
        if (
            self._prev_vx_sign != 0
            and cur_vx_sign != 0
            and cur_vx_sign != self._prev_vx_sign
        ):
            self._oscillation_count += 1
        if (
            self._prev_vy_sign != 0
            and cur_vy_sign != 0
            and cur_vy_sign != self._prev_vy_sign
        ):
            self._oscillation_count += 1
        self._prev_vx_sign = cur_vx_sign
        self._prev_vy_sign = cur_vy_sign

        # trail
        self.trail.append((self.x, self.y))
        if len(self.trail) > cfg.TRAIL_MAX_LEN:
            self.trail.pop(0)

        dist = (ex**2 + ey**2) ** 0.5
        speed = (self.vx**2 + self.vy**2) ** 0.5

        # settle: must hold inside radius with low speed for SETTLE_TICKS consecutive ticks
        if dist < cfg.TARGET_RADIUS and speed < cfg.SETTLE_SPEED:
            self._settle_ticks += 1
            if self._settle_ticks >= cfg.SETTLE_TICKS:
                self.reached = True
        else:
            self._settle_ticks = 0  # drifted out or still moving — reset counter

    @property
    def pos(self) -> Tuple[float, float]:
        return self.x, self.y
