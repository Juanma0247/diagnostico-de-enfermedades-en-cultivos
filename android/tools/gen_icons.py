"""Generate the app's custom icon set as Android vector drawables (res/drawable/ic_*.xml).

All icons share one style: 24x24 viewport, flat fills from the app palette and a rounded
forest-green outline. Edit the shapes here and rerun instead of editing the XML by hand.

Usage (from android/):
  python tools/gen_icons.py
"""
import math
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "app/src/main/res/drawable"
LINE = "#1F4D2B"
W = 1.1

FOREST, LEAF, SPROUT, SOIL, WHEAT, CREAM, BLIGHT = (
  "#1F4D2B", "#4C8C3A", "#9CCB5C", "#6B4A2E", "#E9C46A", "#F7F3E6", "#B5502F",
)


def circle(x, y, r):
  return f"M{x - r},{y}a{r},{r} 0,1 1,{2 * r},0a{r},{r} 0,1 1,{-2 * r},0Z"


def circles(points, r):
  return "".join(circle(x, y, r) for x, y in points)


def gear(cx, cy, r_out, r_in, teeth):
  pts = []
  for i in range(teeth * 4):
    a = 2 * math.pi * i / (teeth * 4)
    r = r_out if i % 4 in (1, 2) else r_in
    pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
  return "M" + "L".join(f"{x:.2f},{y:.2f}" for x, y in pts) + "Z"


def fill(color, d, outline=True):
  return ("f", color, d, outline)


def stroke(color, d, width=W):
  return ("s", color, d, width)


ICONS = {
  # Crops
  "crop_apple": [
    fill("#D64545", "M12,7C9,5 4,6 4,11.5C4,17 8,21 10,20.5C11,20.2 11.5,20 12,20C12.5,20 13,20.2 14,20.5C16,21 20,17 20,11.5C20,6 15,5 12,7Z"),
    stroke(LINE, "M12,7C12,5 12.5,3.5 13.5,2.5"),
    fill(LEAF, "M13,5.5C14,3 17,3 18.5,4C17.5,6 14.5,6.6 13,5.5Z"),
    fill("#FFFFFF", circle(8, 10.5, 1.1), outline=False),
  ],
  "crop_cherry": [
    stroke(LINE, "M8,13.5C9,9 12,6 14,3M16,12.5C15,9 14.5,6 14,3"),
    fill("#B3243B", circle(8, 17, 3.6) + circle(16, 16, 3.6)),
    fill(LEAF, "M14,3C16,1.8 19,2.8 20.5,5C18.5,6.2 15.5,5.2 14,3Z"),
    fill("#FFFFFF", circle(6.8, 15.8, 0.8) + circle(14.8, 14.8, 0.8), outline=False),
  ],
  "crop_peach": [
    fill("#F4A261", "M12,6C7,6 4,9.5 4,13.5C4,18 7.5,21 12,21C16.5,21 20,18 20,13.5C20,9.5 17,6 12,6Z"),
    stroke(LINE, "M12,8C10.4,11 10.4,16 12,20"),
    fill(LEAF, "M12,6C12,3.5 14.5,2 17,2.5C16.5,5 14.5,6.5 12,6Z"),
  ],
  "crop_strawberry": [
    fill("#E63946", "M5,8C5,15 9,21 12,21C15,21 19,15 19,8C16,7 8,7 5,8Z"),
    fill(LEAF, "M4.5,8.2L8,5L10,7L12,3.5L14,7L16,5L19.5,8.2C16,9.2 8,9.2 4.5,8.2Z"),
    fill("#F7E07A", circles([(9, 11.5), (15, 11.5), (12, 13.5), (9.8, 16), (14.2, 16), (12, 18.5)], 0.6), outline=False),
  ],
  "crop_raspberry": [
    fill("#C2185B", circles([(9, 10), (12, 9.3), (15, 10), (7.8, 13), (10.6, 12.6), (13.4, 12.6), (16.2, 13),
                             (9.3, 15.8), (12, 15.6), (14.7, 15.8), (10.6, 18.5), (13.4, 18.5)], 2)),
    fill(LEAF, "M7.5,8L12,3.5L16.5,8C14,7 10,7 7.5,8Z"),
  ],
  "crop_blueberry": [
    fill("#4361A8", circle(8, 15.5, 4.2) + circle(16, 14.5, 4.2) + circle(12, 8.5, 3.8)),
    fill("#2B3A67", circle(8, 13, 0.9) + circle(16, 12, 0.9) + circle(12, 6.2, 0.9), outline=False),
    fill("#FFFFFF", circle(6.5, 16.5, 0.7) + circle(14.5, 15.5, 0.7), outline=False),
  ],
  "crop_grape": [
    stroke(LINE, "M12,7C12,5 13,3.2 15,2.5"),
    fill(LEAF, "M12,6C9,6 6.2,4.3 6,2.2C9,2 11.2,3.6 12,6Z"),
    fill("#6A4C93", circles([(8, 9), (12, 9), (16, 9), (10, 12.6), (14, 12.6), (12, 16.2), (8, 12.6), (16, 12.6), (12, 19.6)], 2.2)),
  ],
  "crop_orange": [
    fill("#F28C28", circle(12, 13.5, 7.8)),
    fill("#E07A1F", circles([(9, 12), (14, 11), (11.5, 16), (15.5, 15.5), (8.5, 16.5)], 0.5), outline=False),
    fill(LEAF, "M12,5.7C13,3 16,2.4 18.5,3.4C17.5,5.9 14.5,6.6 12,5.7Z"),
  ],
  "crop_corn": [
    fill("#F2C94C", "M12,2.5C9.5,2.5 8.5,6.5 8.5,10.5C8.5,14.5 10,18.5 12,20.5C14,18.5 15.5,14.5 15.5,10.5C15.5,6.5 14.5,2.5 12,2.5Z"),
    stroke("#C99A1E", "M9,7H15M8.7,10H15.3M9,13H15M9.8,16H14.2M12,3V19"),
    fill(LEAF, "M12,21.5C7,18.5 4.8,13.5 5.8,8C8,12 10,16 12,21.5Z"),
    fill(SPROUT, "M12,21.5C17,18.5 19.2,13.5 18.2,8C16,12 14,16 12,21.5Z"),
  ],
  "crop_potato": [
    fill("#C8A06A", "M6,9C4,13 6,19 11,19.5C16,20 20,17 19.5,12C19,7 14,5 10,6C8,6.5 7,7.5 6,9Z"),
    fill("#8C6A3E", circles([(9, 11), (14, 9.5), (15.2, 15), (10, 16)], 0.75), outline=False),
  ],
  "crop_pepper": [
    fill("#D62828", "M7,9C5,12 6,19 9,20.5C10.5,21.3 11.5,20 12,19.5C12.5,20 13.5,21.3 15,20.5C18,19 19,12 17,9C15,7.5 9,7.5 7,9Z"),
    stroke(LEAF, "M12,8V5.5C12,4 13,3 14.8,3", 1.8),
    fill(LEAF, "M8.6,8.8C10,7.2 14,7.2 15.4,8.8C13.5,9.6 10.5,9.6 8.6,8.8Z"),
    fill("#FFFFFF", "M8.2,11.5C7.8,13.5 8,16 8.8,17.5", outline=False),
  ],
  "crop_soy": [
    fill(SPROUT, "M4,17C4,11 10,6 17,4C20,3.5 21,5 20,7C18,12 12,18 6,19C4.8,19.2 4,18.5 4,17Z"),
    fill("#E8F0B8", circles([(8, 15.2), (12, 11.6), (16, 8)], 2)),
  ],
  "crop_pumpkin": [
    fill("#E67E22", "M12,7C7,6 3,9 3,13.5C3,18 7,20.5 12,20.5C17,20.5 21,18 21,13.5C21,9 17,6 12,7Z"),
    stroke("#B85C12", "M12,7.5C9.5,10 9.5,17 12,20M12,7.5C14.5,10 14.5,17 12,20M7.5,8C5.5,11 5.5,17 8,19.5M16.5,8C18.5,11 18.5,17 16,19.5"),
    fill(SOIL, "M11,7.5L11.5,3.5H13.5L13,7.5Z"),
  ],
  "crop_tomato": [
    fill("#E53935", "M12,7C7,7 4,10 4,14C4,18 7.5,21 12,21C16.5,21 20,18 20,14C20,10 17,7 12,7Z"),
    fill(LEAF, "M12,9.5L10,6.8L6.8,7.6L8.6,5.4L7.6,3.2L10.8,4.6L12,2.5L13.2,4.6L16.4,3.2L15.4,5.4L17.2,7.6L14,6.8Z"),
    fill("#FFFFFF", circle(8, 12.5, 1), outline=False),
  ],
  # Actions and states
  "camera": [
    fill(CREAM, "M3,8.5C3,7.1 4,6 5.4,6H8L9.5,4H14.5L16,6H18.6C20,6 21,7.1 21,8.5V17.5C21,18.9 20,20 18.6,20H5.4C4,20 3,18.9 3,17.5Z"),
    fill(SPROUT, circle(12, 13, 4.3)),
    fill(LEAF, "M12,15.5C10.2,15.5 9.6,13.8 10,12C11.8,11.6 14,12.2 14,13.6C14,14.7 13.1,15.5 12,15.5Z", outline=False),
    fill(WHEAT, circle(18, 9, 0.9), outline=False),
  ],
  "gallery": [
    fill(CREAM, "M5,4H19C20.1,4 21,4.9 21,6V18C21,19.1 20.1,20 19,20H5C3.9,20 3,19.1 3,18V6C3,4.9 3.9,4 5,4Z"),
    fill(WHEAT, circle(16, 8.5, 2), outline=False),
    fill(LEAF, "M3.6,19L9,11.5L13,16.2L15.5,13.5L20.4,19Z", outline=False),
    fill(SOIL, "M3.5,19.3C8,17.5 16,17.5 20.5,19.3V19.5H3.5Z", outline=False),
  ],
  "leaf": [
    fill(SPROUT, "M5,19C4,11 9,4 20,4C20,15 13,20 5,19Z"),
    stroke(LINE, "M5,19L15,9M9,15H13M11.5,12.5V9.5"),
  ],
  "sun": [
    stroke("#E0A82E", "M12,1.8V4.2M12,19.8V22.2M1.8,12H4.2M19.8,12H22.2M4.8,4.8L6.5,6.5M17.5,17.5L19.2,19.2M4.8,19.2L6.5,17.5M17.5,6.5L19.2,4.8", 2),
    fill(WHEAT, circle(12, 12, 5)),
  ],
  "magnifier": [
    stroke(SOIL, "M14.8,14.8L20.5,20.5", 3),
    fill("#DCEFD0", circle(10, 10, 6.2)),
    fill(BLIGHT, circle(8.6, 9.2, 1.4) + circle(11.8, 11.6, 1), outline=False),
  ],
  "board": [
    fill("#C8A06A", "M5,4H19C20.1,4 21,4.9 21,6V18C21,19.1 20.1,20 19,20H5C3.9,20 3,19.1 3,18V6C3,4.9 3.9,4 5,4Z"),
    stroke("#A07C48", "M6,8.5C10,7.5 14,9.5 18,8.5M6,12.5C10,11.5 14,13.5 18,12.5M6,16.5C10,15.5 14,17.5 18,16.5"),
  ],
  "hat": [
    fill(WHEAT, "M7,13.5C7,8.5 9,6 12,6C15,6 17,8.5 17,13.5Z"),
    fill(WHEAT, "M2,15.5C2,13.8 7,13 12,13C17,13 22,13.8 22,15.5C22,17 17,17.6 12,17.6C7,17.6 2,17 2,15.5Z"),
    fill(BLIGHT, "M7.1,11.6H16.9V13.3H7.1Z"),
  ],
  "healthy": [
    fill(SPROUT, circle(12, 12, 9)),
    stroke(LINE, "M7.5,12.5L10.5,15.5L16.5,9", 2.2),
  ],
  "disease": [
    fill("#C9B458", "M5,19C4,11 9,4 20,4C20,15 13,20 5,19Z"),
    stroke(LINE, "M5,19L15,9"),
    fill(BLIGHT, circle(10, 9.5, 1.6) + circle(15.5, 13, 1.3) + circle(9, 15, 1.1) + circle(14.5, 7, 0.9), outline=False),
  ],
  "microbe": [
    stroke(LINE, "M12,2.5V5M12,19V21.5M2.5,12H5M19,12H21.5M5.3,5.3L7,7M17,17L18.7,18.7M5.3,18.7L7,17M17,7L18.7,5.3"),
    fill("#E07A5F", circle(12, 12, 7)),
    fill(BLIGHT, circle(9.5, 10, 1.5) + circle(14, 13.5, 1.8) + circle(10.5, 15, 0.8), outline=False),
  ],
  "sprayer": [
    fill(LEAF, "M8,10.5H16V19.8C16,20.9 15.1,21.5 14,21.5H10C8.9,21.5 8,20.9 8,19.8Z"),
    fill(SOIL, "M10,6.5H14V10.5H10Z"),
    fill(SOIL, "M9.5,4H16.5V6.5H9.5Z"),
    fill(CREAM, "M9.5,13H14.5V17.5H9.5Z", outline=False),
    fill(SPROUT, circles([(19, 3.2), (20.4, 5.2), (19, 7.2)], 0.9), outline=False),
  ],
  "sprout": [
    stroke(LINE, "M12,19V11"),
    fill(SPROUT, "M12,13.5C12,9.5 9,7.5 5,7.5C5,11.5 8,13.5 12,13.5Z"),
    fill(LEAF, "M12,11C12,7 15,4.5 19,4.5C19,8.5 16,11 12,11Z"),
    fill(SOIL, "M4.5,21C4.5,19 8,18 12,18C16,18 19.5,19 19.5,21Z"),
  ],
  "cloud": [
    fill("#D9D4C3", "M7,18C4.5,18 3,16.3 3,14.3C3,12.4 4.4,10.9 6.3,10.7C6.9,7.9 9.2,6 12,6C14.7,6 17,7.9 17.6,10.5C19.6,10.7 21,12.3 21,14.3C21,16.3 19.5,18 17.5,18Z"),
    stroke(LINE, "M9,13.5H9.01M15,13.5H15.01", 2),
    stroke(LINE, "M10,16C11.3,15.2 12.7,15.2 14,16"),
  ],
  "info": [
    fill(WHEAT, circle(12, 12, 9)),
    stroke(LINE, "M12,11V16.5M12,7.6V7.7", 2.2),
  ],
  "bolt": [
    fill(WHEAT, "M13.5,2L5,13.5H11L10,22L19,9.5H13Z"),
  ],
  "warning": [
    fill(WHEAT, "M12,3L22,20H2Z"),
    stroke(LINE, "M12,9.5V14M12,16.8V16.9", 2),
  ],
  "offline": [
    fill("#D9D4C3", "M7,18C4.5,18 3,16.3 3,14.3C3,12.4 4.4,10.9 6.3,10.7C6.9,7.9 9.2,6 12,6C14.7,6 17,7.9 17.6,10.5C19.6,10.7 21,12.3 21,14.3C21,16.3 19.5,18 17.5,18Z"),
    stroke(BLIGHT, "M4,4L20,20", 2),
  ],
  "phone": [
    fill(FOREST, "M8,2H16C17.1,2 18,2.9 18,4V20C18,21.1 17.1,22 16,22H8C6.9,22 6,21.1 6,20V4C6,2.9 6.9,2 8,2Z"),
    fill(CREAM, "M7.5,4.5H16.5V18.5H7.5Z", outline=False),
    fill(SPROUT, "M9,16C8.6,11 11,8 15,7.5C15,12 12.5,15.5 9,16Z", outline=False),
  ],
  "lock": [
    stroke(LINE, "M8,10.5V7.5C8,5.3 9.8,3.5 12,3.5C14.2,3.5 16,5.3 16,7.5V10.5", 2),
    fill(WHEAT, "M6,10.5H18C18.6,10.5 19,10.9 19,11.5V20C19,20.6 18.6,21 18,21H6C5.4,21 5,20.6 5,20V11.5C5,10.9 5.4,10.5 6,10.5Z"),
    fill(SOIL, circle(12, 15, 1.5) + "M11.4,15.5H12.6V18H11.4Z", outline=False),
  ],
  "chip": [
    stroke(LINE, "M9,2.5V5M12,2.5V5M15,2.5V5M9,19V21.5M12,19V21.5M15,19V21.5M2.5,9H5M2.5,12H5M2.5,15H5M19,9H21.5M19,12H21.5M19,15H21.5"),
    fill(LEAF, "M6.5,5H17.5C18.3,5 19,5.7 19,6.5V17.5C19,18.3 18.3,19 17.5,19H6.5C5.7,19 5,18.3 5,17.5V6.5C5,5.7 5.7,5 6.5,5Z"),
    fill(SPROUT, "M9,15C8.7,11.5 10.5,9.2 15,9C15,12.8 12.5,14.8 9,15Z", outline=False),
  ],
  "school": [
    fill(SOIL, "M12,4L22,9L12,14L2,9Z"),
    fill(LEAF, "M6,11.2V15.5C6,17 9,18.8 12,18.8C15,18.8 18,17 18,15.5V11.2L12,14.2Z"),
    stroke(WHEAT, "M20.5,9.8V15", 1.4),
  ],
  "settings": [
    fill(CREAM, gear(12, 12, 9.5, 7.2, 8)),
    fill(SPROUT, circle(12, 12, 3)),
  ],
  "back": [
    stroke(CREAM, "M15,4.5L7.5,12L15,19.5", 2.6),
  ],
}


def render(layers):
  out = []
  for layer in layers:
    if layer[0] == "f":
      _, color, d, outline = layer
      extra = f'\n    android:strokeColor="{LINE}"\n    android:strokeWidth="{W}"\n    android:strokeLineJoin="round"' if outline else ""
      out.append(f'  <path\n    android:fillColor="{color}"{extra}\n    android:pathData="{d}" />')
    else:
      _, color, d, width = layer
      out.append(
        f'  <path\n    android:strokeColor="{color}"\n    android:strokeWidth="{width}"\n'
        f'    android:strokeLineCap="round"\n    android:strokeLineJoin="round"\n    android:pathData="{d}" />'
      )
  body = "\n".join(out)
  return (
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<vector xmlns:android="http://schemas.android.com/apk/res/android"\n'
    '  android:width="24dp"\n  android:height="24dp"\n'
    '  android:viewportWidth="24"\n  android:viewportHeight="24">\n'
    f"{body}\n</vector>\n"
  )


if __name__ == "__main__":
  for name, layers in ICONS.items():
    (OUT / f"ic_{name}.xml").write_text(render(layers), encoding="utf-8")
