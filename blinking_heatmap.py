
import requests
import math
from PIL import Image, ImageDraw
from datetime import date, timedelta

# -----------------------------
# GITHUB USERNAME
# -----------------------------
USERNAME = "Ishavijay"

# -----------------------------
# FETCH CONTRIBUTION DATA
# -----------------------------
url = f"https://github-contributions-api.jogruber.de/v4/{USERNAME}"

response = requests.get(url, timeout=30)
response.raise_for_status()

contributions = response.json()["contributions"]

daily = {
    item["date"]: item["count"]
    for item in contributions
}

# -----------------------------
# DATE RANGE
# -----------------------------
end = date.today()
start = end - timedelta(days=364)

dates = [start + timedelta(days=i) for i in range(365)]

# -----------------------------
# HEATMAP DESIGN
# -----------------------------
CELL = 18
GAP = 5
STEP = CELL + GAP

WIDTH = 1250
HEIGHT = 280

START_X = 55
START_Y = 75

# -----------------------------
# CONTRIBUTION DOTS
# -----------------------------
dots = []

for d in dates:

    count = daily.get(d.isoformat(), 0)

    day_offset = (d - start).days + start.weekday()

    col = day_offset // 7
    row = d.weekday()

    x = START_X + col * STEP
    y = START_Y + row * STEP

    for j in range(count):

        dot_col = j % 4
        dot_row = j // 4

        dx = x + 3 + dot_col * 3.5
        dy = y + 3 + dot_row * 3.5

        dots.append((dx, dy, len(dots)))

# -----------------------------
# ANIMATION
# -----------------------------
frames = []
FRAME_COUNT = 32

for frame in range(FRAME_COUNT):

    img = Image.new(
        "RGB",
        (WIDTH, HEIGHT),
        "#0d1117"
    )

    draw = ImageDraw.Draw(img)

    # Heading
    draw.text(
        (START_X, 20),
        f"{USERNAME} | BLINKING CONTRIBUTION MAP",
        fill="#ffffff"
    )

    # Draw calendar squares
    for d in dates:

        day_offset = (d - start).days + start.weekday()

        col = day_offset // 7
        row = d.weekday()

        x = START_X + col * STEP
        y = START_Y + row * STEP

        count = daily.get(d.isoformat(), 0)

        base_color = "#163b28" if count else "#161b22"

        draw.rounded_rectangle(
            (x, y, x + CELL, y + CELL),
            radius=4,
            fill=base_color
        )

    # Draw blinking contribution dots
    for x, y, index in dots:

        phase = (
            frame * 2 * math.pi / FRAME_COUNT
            + index * 0.47
        )

        brightness = (math.sin(phase) + 1) / 2

        green = int(100 + brightness * 155)
        red = int(10 + brightness * 20)

        color = (red, green, 35)

        radius = 1.2 + brightness * 1.2

        draw.ellipse(
            (
                x - radius,
                y - radius,
                x + radius,
                y + radius
            ),
            fill=color
        )

    # Contribution total
    total = sum(daily.get(d.isoformat(), 0) for d in dates)

    draw.text(
        (START_X, 245),
        f"365 DAYS | {total} CONTRIBUTIONS",
        fill="#39d353"
    )

    frames.append(img)

# -----------------------------
# SAVE GIF
# -----------------------------
frames[0].save(
    "blinking_github.gif",
    save_all=True,
    append_images=frames[1:],
    duration=90,
    loop=0,
    optimize=True
)

print("Successfully created blinking_github.gif!")
