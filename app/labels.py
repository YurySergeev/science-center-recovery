"""Words and colors shared by the pages and charts (no Streamlit here)."""

PATTERNS = ["Recovered", "Still below", "Grew"]
COLORS = {"Recovered": "#1f4e79", "Still below": "#c0504d", "Grew": "#4f9a5b"}   # the report's colors
FIELD = "All organizations"
INK = "#111111"
GRAY = "#7f7f7f"
ACCENT = "#d4002a"                                                                # the main site's red
WRITEUP = "https://yurysergeev.github.io/science-center-recovery/"

DISTANCES = {"dtw": "DTW (a curve may shift by one year)", "euclidean": "Plain (year by year)"}
MODELS = {"decision tree": "Decision tree", "random forest": "Random forest", "LightGBM": "LightGBM"}
TRAITS = {"none": "nothing (all 17 traits)", "size": "size", "money": "money", "region": "region",
          "institution type": "institution type", "governance": "governance", "fiscal-year end": "fiscal-year end"}
RULE_FEATURES = {"baseline_attendance": "pre-pandemic attendance", "earned_share": "earned-income share",
                 "exhibit_space": "exhibit space", "expenses_per_visitor": "expenses per visitor",
                 "inst_type": "institution type", "region": "region", "revenue_per_visitor": "revenue per visitor",
                 "revenue_size": "revenue"}
INST_WORDS = {"science": "science center", "children": "children's museum", "other": "other"}
HORIZONS = {1: "1 year ahead", 2: "2 years ahead", 3: "3 years ahead"}


def fy(year: int) -> str:
    """2025 -> 'FY25'."""
    return f"FY{int(year) % 100:02d}"


def _lighter(hex_color: str, amount: float) -> str:
    """Mix a color with white: amount 0 = unchanged, 1 = white."""
    h = hex_color.lstrip("#")
    rgb = [int(h[i:i + 2], 16) for i in (0, 2, 4)]
    return "#" + "".join(f"{round(c + (255 - c) * amount):02x}" for c in rgb)


def color_for(label: str) -> str:
    """Line color for a group label: its pattern's color, a lighter shade for each later letter ('Recovered B');
    black for the whole field, gray for anything else."""
    if label == FIELD:
        return INK
    base, letter = label, ""
    head, _, tail = label.rpartition(" ")
    if head and len(tail) == 1 and tail.isupper():
        base, letter = head, tail
    if base not in COLORS:
        return GRAY
    return _lighter(COLORS[base], min(0.25 * (ord(letter) - 65), 0.75)) if letter else COLORS[base]


def rule_words(item: str) -> str:
    """'baseline_attendance=high' -> 'pre-pandemic attendance: high'."""
    feature, _, value = item.partition("=")
    if feature == "inst_type":
        value = INST_WORDS.get(value, value)
    return f"{RULE_FEATURES.get(feature, feature.replace('_', ' '))}: {value}"
