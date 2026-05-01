"""Entry point — swarm game loop + GA orchestration."""

from __future__ import annotations
import sys
import pygame

from . import config as cfg
from .simulation import SwarmSimulation, evaluate_population
from .genetic import init_population, next_generation
from .renderer import Renderer
from .utils import save_best, log_generation


def main():
    renderer = Renderer()
    swarm = SwarmSimulation()
    population = init_population(cfg.POP_SIZE)
    generation = 1
    best_fitness = float("inf")
    best_genome = None
    fitness_history: list[float] = []

    speed_idx = 0
    speed_factor = cfg.SPEED_FACTORS[speed_idx]
    paused = False
    state = "training"

    def run_generation():
        nonlocal population, generation, best_fitness, best_genome

        # 1. headless fitness eval
        evaluate_population(population)
        population.sort(key=lambda i: i.fitness)
        gen_best = population[0]

        # 2. update all-time best
        if gen_best.fitness < best_fitness:
            best_fitness = gen_best.fitness
            best_genome = gen_best.genome.copy()
            save_best(best_genome, best_fitness)

        fitness_history.append(best_fitness)

        # 3. log every drone this generation
        log_generation(generation, population, best_fitness)

        print(
            f"[GA] gen={generation:03d}  "
            f"best_run={best_fitness:.4f}  "
            f"gen_best={gen_best.fitness:.4f}"
        )

        # 4. evolve
        population[:] = next_generation(population)
        generation += 1

        # 5. load ALL drones into swarm for live render
        swarm.load(population)  # uses pre-sorted fitness order

    # first gen
    run_generation()
    state = "swarm"

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    paused = not paused
                elif event.key == pygame.K_r:
                    population = init_population(cfg.POP_SIZE)
                    generation = 1
                    best_fitness = float("inf")
                    best_genome = None
                    fitness_history.clear()
                    state = "training"
                    run_generation()
                    state = "swarm"
                elif event.key == pygame.K_n:
                    state = "training"
                    run_generation()
                    state = "swarm"
                elif event.key == pygame.K_d:
                    renderer.toggle_debug()
                elif event.key == pygame.K_t:
                    renderer.toggle_trail()
                elif event.key == pygame.K_v:
                    speed_idx = (speed_idx + 1) % len(cfg.SPEED_FACTORS)
                    speed_factor = cfg.SPEED_FACTORS[speed_idx]

        if not paused and state == "swarm":
            for _ in range(speed_factor):
                swarm.step(cfg.DT)
                if swarm.done:
                    state = "training"
                    run_generation()
                    state = "swarm"
                    break

        renderer.draw(
            swarm=swarm,
            generation=generation - 1,
            best_fitness=best_fitness,
            best_genome=best_genome,
            state=state,
            speed_factor=speed_factor,
            history=fitness_history,
        )
        renderer.tick(cfg.FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
