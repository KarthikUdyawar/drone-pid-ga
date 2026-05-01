# =============================================================================
# config.py — single source of truth for ALL tunable parameters
# =============================================================================

# ── Screen ────────────────────────────────────────────────────────────────────
SCREEN_W = 900
SCREEN_H = 700
FPS = 60
TITLE = "Self-Tuning Drone  |  PID + GA"

# ── Colors ────────────────────────────────────────────────────────────────────
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
BG_COLOR = (15, 15, 30)
DRONE_COLOR = (80, 200, 255)
TARGET_COLOR = (255, 80, 80)
TRAIL_COLOR = (40, 100, 160)
START_COLOR = (100, 255, 100)
TEXT_COLOR = (220, 220, 220)
ACCENT = (255, 200, 50)

# Derived / accent colors (keep here so renderer has no inline tuples)
SETTLE_ARC_COLOR = (80, 255, 120)  # green arc on target while settling
SETTLED_LABEL_COLOR = (100, 255, 120)  # "SETTLED" text
BEST_DRONE_RING = (255, 220, 50)  # crown ring around best drone
BEST_TRAIL_COLOR = (200, 180, 50)  # max brightness of best trail
BANNER_BG_COLOR = (10, 10, 25, 180)  # training banner bg (RGBA)
CHART_BG_COLOR = (30, 30, 50)
CHART_BORDER_COLOR = (60, 60, 90)

# ── Simulation physics ────────────────────────────────────────────────────────
DT = 0.05  # physics timestep (s)
MAX_SIM_TIME = 10.0  # seconds per generation
TARGET_RADIUS = 15  # px — landing zone radius
DAMPING = 0.98  # velocity damping per tick
MAX_ACCEL = 300  # px/s² — PID output scale
MAX_VELOCITY = 400  # px/s — velocity clamp
DRONE_RADIUS = 10  # px — visual radius of best drone
DRONE_RADIUS_OTHER = 6  # px — visual radius of non-best drones
EPSILON = 1e-9  # small float to avoid divide-by-zero

# Start / target (px)
START_POS = (150, 350)
TARGET_POS = (750, 350)

# ── Settle (landing) condition ────────────────────────────────────────────────
SETTLE_TICKS = 20  # consecutive ticks needed inside zone + low speed
SETTLE_SPEED = 30  # px/s — max speed to count as settled

# ── PID search-space bounds ───────────────────────────────────────────────────
PID_BOUNDS = {
    "Kp": (0.1, 10.0),
    "Ki": (0.0, 2.0),
    "Kd": (0.0, 5.0),
}
GENOME_SIZE = 6  # [Kp_x, Ki_x, Kd_x, Kp_y, Ki_y, Kd_y]
PID_OUTPUT_MIN = -1.0
PID_OUTPUT_MAX = 1.0

# ── Genetic Algorithm ─────────────────────────────────────────────────────────
POP_SIZE = 30
NUM_GENERATIONS = 50
MUTATION_RATE = 0.15
MUTATION_SCALE = 0.3  # Gaussian std-dev of perturbation
CROSSOVER_RATE = 0.7
ELITISM_COUNT = 4
TOURNAMENT_SIZE = 4

# ── Fitness weights ───────────────────────────────────────────────────────────
W_DISTANCE = 2.0
W_TIME = 0.5
W_OSCILLATION = 0.3
W_OVERSHOOT = 0.4
W_EFFICIENCY = 0.6  # penalise path_length > displacement

# ── Rendering — sizes & layout ────────────────────────────────────────────────
TRAIL_MAX_LEN = 300
SPEED_FACTORS = [1, 5, 20]  # cycle with V key

FONT_SIZE_LG = 18
FONT_SIZE_SM = 14
FONT_NAME = "monospace"

TARGET_CROSSHAIR_LEN = 12  # px half-length of target crosshair lines
TARGET_RING_OFFSET = 6  # px extra radius of settle arc ring
TARGET_RING_WIDTH = 3  # px arc stroke width
TARGET_CIRCLE_WIDTH = 2  # px target circle stroke width
START_MARKER_RADIUS = 6  # px start position dot radius
START_MARKER_WIDTH = 2  # px start dot stroke width

ROTOR_ANGLES = [45, 135, 225, 315]  # degrees
ROTOR_ARM_SCALE = 1.6  # arm length = DRONE_RADIUS * scale
ROTOR_TIP_RADIUS = 3  # px rotor tip dot radius
ROTOR_ARM_WIDTH = 2  # px arm line width
BEST_RING_OFFSET = 3  # px crown ring offset from drone radius
SETTLED_LABEL_OFFSET = 18  # px above drone for "SETTLED" text

DRONE_DIM_ALPHA_MAX = 180  # max channel value for non-best drones
DRONE_DIM_ALPHA_MIN_RATIO = 0.7  # worst drone = max * (1 - ratio)
PULSE_SPEED = 0.15  # sin frequency for settled pulse
PULSE_MIN = 0.6  # min brightness during pulse
PULSE_RANGE = 0.4  # amplitude of pulse

OVERLAY_X = 10  # px left edge of debug overlay
OVERLAY_Y = 10  # px top edge of debug overlay
OVERLAY_LINE_HEIGHT = 20  # px between overlay lines
OVERLAY_SEPARATOR = "─" * 24

CHART_W = 200  # px width of fitness history chart
CHART_H = 80  # px height of fitness history chart
CHART_PADDING = 4  # px bottom padding inside chart
CHART_TITLE_OFFSET = 2  # px from top of chart for title
CHART_TITLE_X_OFFSET = 4  # px from left of chart for title
CHART_MARGIN = 10  # px from screen right / top edge

BANNER_PAD_X = 20  # px horizontal padding inside training banner
BANNER_PAD_Y = 10  # px vertical padding inside training banner
BANNER_DOTS_INTERVAL = 20  # ticks per dot cycle frame
BANNER_DOTS_MAX = 4  # max dots in "Training gen...."
