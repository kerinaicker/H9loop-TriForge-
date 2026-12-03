"""Central configuration constants for H9loop TriForge."""

from pathlib import Path

MODEL = "gemini-3.6-flash"
MAX_ATTEMPTS = 2
MAX_IDEA_CHARS = 1000
MAX_BUILD_FILES = 8
MAX_FILE_KB = 200

APP_TITLE = "H9loop TriForge"
APP_TAGLINE = "Idea in. App out."
PRIVACY_WARNING = "Free tier: do not enter confidential or client information."

OUTPUT_ROOT = Path("output")
MAX_PROJECT_NAME_CHARS = 40

PLAN_DIR_NAME = "01_plan"
DESIGN_DIR_NAME = "02_design"
BUILD_DIR_NAME = "03_build"

PLAN_FILES = (
    "prd.md",
    "user_stories.md",
    "feature_priority.md",
    "architecture.md",
)

DESIGN_FILES = (
    "design_system.md",
    "screen_specs.md",
    "prototype.html",
    "accessibility.md",
)

BUILD_PLAN_FILE = "build_plan.md"

ALLOWED_EXTENSIONS = (".md", ".html", ".css", ".js", ".json", ".txt")

MIN_MUST_FEATURES = 3
MAX_MUST_FEATURES = 5
MIN_USER_STORIES = 5
MAX_USER_STORIES = 8
MIN_BUTTON_HEIGHT_PX = 44

RETRY_DELAYS_SECONDS = (20, 40, 60)

STATUS_IN_PROGRESS = "IN PROGRESS"
STATUS_PASS = "PASS"
STATUS_NEEDS_HUMAN = "NEEDS HUMAN"

STAGE_WAITING = "WAITING"
STAGE_DONE = "DONE"
STAGE_NEEDS_HUMAN = "NEEDS HUMAN"

MSG_MISSING_API_KEY = "Check GEMINI_API_KEY in .env"
MSG_MODEL_UNAVAILABLE = (
    "The selected Gemini model is unavailable on your free tier. "
    "Check MODEL in config.py and select a free-tier-supported Gemini Flash model. "
    "Update MODEL in config.py. Select a model available on your Gemini API Free Tier."
)
