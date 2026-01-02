"""Screenshot capture and simple annotation helpers.

- `capture_chart_screenshot(url, out_path, width, height, delay)` is a Selenium-compatible helper (kept for reference).
- `capture_chart_screenshot_playwright(url, out_path, ...)` is the recommended implementation that uses Playwright and is used in CI.
- `annotate_placeholder(img_path, out_path, annotations)` uses Pillow to draw boxes/text placeholders
  for MSS, FVG, Liquidity levels.

Note: Prefer Playwright in CI for reproducible browser testing; the Selenium helper is kept for compatibility.
"""
from __future__ import annotations

from pathlib import Path
from typing import List, Dict
from PIL import Image, ImageDraw, ImageFont
import time




def capture_chart_screenshot_playwright(url: str, out_path: str, width: int = 1280, height: int = 720, delay: float = 2.0):
    """Capture a screenshot of the given URL using Playwright (synchronous API).

    This is an alternative to Selenium and is helpful for CI where Playwright's
    browsers are preinstalled and managed. Returns out_path (str).
    """
    from playwright.sync_api import sync_playwright

    outp = Path(out_path)
    outp.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={'width': width, 'height': height})
        page.goto(url)
        page.wait_for_timeout(int(delay * 1000))
        page.screenshot(path=str(outp))
        browser.close()
    return str(outp)


def annotate_placeholder(img_path: str, out_path: str, annotations: List[Dict[str, str]]):
    """Open `img_path`, draw placeholder annotations, save to `out_path`.

    annotations: list of {"type": "FVG"|"MSS"|"Liquidity", "label": str, "box": [x1,y1,x2,y2]}

    Returns out_path (str)
    """
    src = Image.open(img_path).convert('RGBA')
    draw = ImageDraw.Draw(src)
    try:
        font = ImageFont.load_default()
    except Exception:
        font = None

    for ann in annotations:
        box = ann.get('box', [10, 10, 200, 80])
        label = ann.get('label', ann.get('type', ''))
        # Draw rectangle
        draw.rectangle(box, outline=(255, 0, 0, 255), width=3)
        # Draw label background
        draw.rectangle([box[0], box[1]-18, box[0]+len(label)*6+10, box[1]], fill=(255,0,0,180))
        draw.text((box[0]+3, box[1]-16), label, fill=(255,255,255,255), font=font)

    outp = Path(out_path)
    outp.parent.mkdir(parents=True, exist_ok=True)
    src.save(outp)
    return str(outp)


# Example convenience function used by webhook processor to create an annotation placeholder
def create_sample_annotated_image(out_path: str):
    # Create a simple blank image and annotate placeholders
    p = Path(out_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new('RGBA', (1280, 720), (30, 30, 30, 255))
    img.save(p)
    ann = [
        {'type': 'FVG', 'label': 'FVG Placeholder', 'box': [100, 200, 400, 300]},
        {'type': 'MSS', 'label': 'MSS Placeholder', 'box': [600, 100, 900, 160]},
        {'type': 'Liquidity', 'label': 'Liquidity Placeholder', 'box': [200, 400, 1100, 420]},
    ]
    return annotate_placeholder(str(p), str(p.with_name(p.stem + '_annotated.png')), ann)
