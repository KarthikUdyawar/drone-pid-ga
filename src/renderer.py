"""Pygame rendering — swarm mode. No magic numbers; all values from config."""

from __future__ import annotations
import pygame
import math
from typing import List

from . import config as cfg
from .simulation import SwarmSimulation


class Renderer:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((cfg.SCREEN_W, cfg.SCREEN_H))
        pygame.display.set_caption(cfg.TITLE)
        self.clock = pygame.time.Clock()
        self._font_lg = pygame.font.SysFont(cfg.FONT_NAME, cfg.FONT_SIZE_LG, bold=True)
        self._font_sm = pygame.font.SysFont(cfg.FONT_NAME, cfg.FONT_SIZE_SM)
        self._show_debug = True
        self._show_trail = True
        self._tick = 0

    def toggle_debug(self):
        self._show_debug = not self._show_debug

    def toggle_trail(self):
        self._show_trail = not self._show_trail

    def draw(
        self,
        swarm: SwarmSimulation,
        generation: int,
        best_fitness: float,
        best_genome,
        state: str,
        speed_factor: int,
        history: List[float],
    ):
        self._tick += 1
        self.screen.fill(cfg.BG_COLOR)

        self._draw_target(swarm.target, swarm.settle_progress)
        self._draw_start(swarm.start)

        if swarm.agents:
            for agent in reversed(swarm.agents):  # worst → best (best on top)
                is_best = agent.rank == 0
                if self._show_trail:
                    self._draw_trail(agent.drone.trail, is_best)
                self._draw_drone(agent.drone, agent.rank, len(swarm.agents), is_best)

        if self._show_debug:
            self._draw_overlay(
                generation,
                best_fitness,
                best_genome,
                state,
                speed_factor,
                swarm.elapsed,
                swarm.alive_count,
                len(swarm.agents),
            )
            self._draw_history(history)

        if state == "training":
            self._draw_training_banner()

        pygame.display.flip()

    def tick(self, fps: int = cfg.FPS):
        self.clock.tick(fps)

    # ── private ──────────────────────────────────────────────────────────────

    def _draw_target(self, pos, settle_progress: float):
        x, y = int(pos[0]), int(pos[1])
        if settle_progress > 0:
            r_outer = cfg.TARGET_RADIUS + cfg.TARGET_RING_OFFSET
            rect = pygame.Rect(x - r_outer, y - r_outer, r_outer * 2, r_outer * 2)
            end_angle = -math.pi / 2 + settle_progress * 2 * math.pi
            pygame.draw.arc(
                self.screen,
                cfg.SETTLE_ARC_COLOR,
                rect,
                -math.pi / 2,
                end_angle,
                cfg.TARGET_RING_WIDTH,
            )
        pygame.draw.circle(
            self.screen,
            cfg.TARGET_COLOR,
            (x, y),
            cfg.TARGET_RADIUS,
            cfg.TARGET_CIRCLE_WIDTH,
        )
        cl = cfg.TARGET_CROSSHAIR_LEN
        pygame.draw.line(self.screen, cfg.TARGET_COLOR, (x - cl, y), (x + cl, y), 1)
        pygame.draw.line(self.screen, cfg.TARGET_COLOR, (x, y - cl), (x, y + cl), 1)

    def _draw_start(self, pos):
        x, y = int(pos[0]), int(pos[1])
        pygame.draw.circle(
            self.screen,
            cfg.START_COLOR,
            (x, y),
            cfg.START_MARKER_RADIUS,
            cfg.START_MARKER_WIDTH,
        )

    def _drone_color(
        self,
        rank: int,
        total: int,
        is_best: bool,
        reached: bool,
        settle_progress: float,
    ):
        if is_best:
            if reached:
                pulse = cfg.PULSE_MIN + cfg.PULSE_RANGE * math.sin(
                    self._tick * cfg.PULSE_SPEED
                )
                r, g, b = cfg.BEST_DRONE_RING
                return (int(r * pulse), int(g * pulse), int(b * (1 - pulse) * 0.2 + 20))
            sp = settle_progress
            base = cfg.DRONE_COLOR
            gold = cfg.BEST_DRONE_RING
            return (
                int(base[0] + (gold[0] - base[0]) * sp),
                int(base[1] + (gold[1] - base[1]) * sp),
                int(base[2] * (1 - sp)),
            )
        t = rank / max(total - 1, 1)
        alpha = int(cfg.DRONE_DIM_ALPHA_MAX * (1 - t * cfg.DRONE_DIM_ALPHA_MIN_RATIO))
        return (30, alpha // 3, alpha)

    def _draw_trail(self, trail, is_best: bool):
        if len(trail) < 2:
            return
        n = len(trail)
        peak = cfg.BEST_TRAIL_COLOR
        for i in range(1, n):
            frac = i / n
            if is_best:
                color = (int(peak[0] * frac), int(peak[1] * frac), peak[2])
            else:
                v = int(60 * frac)
                color = (v // 4, v // 3, v)
            pygame.draw.line(
                self.screen,
                color,
                (int(trail[i - 1][0]), int(trail[i - 1][1])),
                (int(trail[i][0]), int(trail[i][1])),
                1,
            )

    def _draw_drone(self, drone, rank: int, total: int, is_best: bool):
        x, y = int(drone.x), int(drone.y)
        sp = min(1.0, drone._settle_ticks / cfg.SETTLE_TICKS)
        r = cfg.DRONE_RADIUS if is_best else cfg.DRONE_RADIUS_OTHER
        color = self._drone_color(rank, total, is_best, drone.reached, sp)

        pygame.draw.circle(self.screen, color, (x, y), r)

        if is_best:
            arm_color = cfg.BEST_DRONE_RING if drone.reached else cfg.ACCENT
            for angle in cfg.ROTOR_ANGLES:
                rad = math.radians(angle)
                ex = x + int(r * cfg.ROTOR_ARM_SCALE * math.cos(rad))
                ey = y + int(r * cfg.ROTOR_ARM_SCALE * math.sin(rad))
                pygame.draw.line(
                    self.screen, color, (x, y), (ex, ey), cfg.ROTOR_ARM_WIDTH
                )
                pygame.draw.circle(
                    self.screen, arm_color, (ex, ey), cfg.ROTOR_TIP_RADIUS
                )
            pygame.draw.circle(
                self.screen, cfg.BEST_DRONE_RING, (x, y), r + cfg.BEST_RING_OFFSET, 1
            )
            if drone.reached:
                surf = self._font_sm.render("SETTLED", True, cfg.SETTLED_LABEL_COLOR)
                self.screen.blit(
                    surf, (x - surf.get_width() // 2, y - r - cfg.SETTLED_LABEL_OFFSET)
                )

    def _draw_training_banner(self):
        dots = "." * (
            1 + (self._tick // cfg.BANNER_DOTS_INTERVAL) % cfg.BANNER_DOTS_MAX
        )
        text = f"Training gen{dots}"
        surf = self._font_lg.render(text, True, cfg.ACCENT)
        cx = cfg.SCREEN_W // 2 - surf.get_width() // 2
        cy = cfg.SCREEN_H // 2 - surf.get_height() // 2
        bg = pygame.Surface(
            (surf.get_width() + cfg.BANNER_PAD_X, surf.get_height() + cfg.BANNER_PAD_Y),
            pygame.SRCALPHA,
        )
        bg.fill(cfg.BANNER_BG_COLOR)
        self.screen.blit(bg, (cx - cfg.BANNER_PAD_X // 2, cy - cfg.BANNER_PAD_Y // 2))
        self.screen.blit(surf, (cx, cy))

    def _draw_overlay(
        self, gen, best_fit, best_genome, state, speed, elapsed, alive, total
    ):
        lines = [
            f"Gen   : {gen}",
            f"Best  : {best_fit:.2f}",
            f"Time  : {elapsed:.2f}s",
            f"Speed : x{speed}",
            f"State : {state}",
            f"Alive : {alive}/{total}",
        ]
        if best_genome is not None:
            g = best_genome
            lines += [
                cfg.OVERLAY_SEPARATOR,
                f"Kp_x={g[0]:.2f} Ki_x={g[1]:.2f} Kd_x={g[2]:.2f}",
                f"Kp_y={g[3]:.2f} Ki_y={g[4]:.2f} Kd_y={g[5]:.2f}",
            ]
        ox, oy = cfg.OVERLAY_X, cfg.OVERLAY_Y
        for i, line in enumerate(lines):
            surf = self._font_sm.render(line, True, cfg.TEXT_COLOR)
            self.screen.blit(surf, (ox, oy + i * cfg.OVERLAY_LINE_HEIGHT))

    def _draw_history(self, history: List[float]):
        if len(history) < 2:
            return
        pw, ph = cfg.CHART_W, cfg.CHART_H
        px = cfg.SCREEN_W - pw - cfg.CHART_MARGIN
        py = cfg.CHART_MARGIN
        pygame.draw.rect(self.screen, cfg.CHART_BG_COLOR, (px, py, pw, ph))
        pygame.draw.rect(self.screen, cfg.CHART_BORDER_COLOR, (px, py, pw, ph), 1)
        title = self._font_sm.render("Best fitness / gen", True, cfg.ACCENT)
        self.screen.blit(
            title, (px + cfg.CHART_TITLE_X_OFFSET, py + cfg.CHART_TITLE_OFFSET)
        )
        vals = history[-pw:]
        mn, mx = min(vals), max(vals)
        span = mx - mn if mx != mn else 1
        pts = []
        for i, v in enumerate(vals):
            ppx = px + int(i * pw / len(vals))
            ppy = (
                py
                + ph
                - cfg.CHART_PADDING
                - int((v - mn) / span * (ph - cfg.FONT_SIZE_SM))
            )
            pts.append((ppx, ppy))
        if len(pts) > 1:
            pygame.draw.lines(self.screen, cfg.ACCENT, False, pts, 1)
