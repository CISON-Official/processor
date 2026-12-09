#!/usr/bin/env python3
import hashlib
import hmac
import random
import string
import uuid
from pathlib import Path

from celery import Celery
from celery.utils.log import get_task_logger
from decouple import config
from PIL import Image, ImageDraw, ImageFont
from typing import Any, Callable

from src.api_caller import create_certification
from src.qr_generator import( generate_qr_image,add_qr_to_template)

logger = get_task_logger(__name__)

BASE_DIR = Path(__file__).resolve().parent.parent.parent
TEMPLATE_PATH = BASE_DIR / "assets" / "media" / "presentation_certificate_template.png"
NAME_FONT_PATH = BASE_DIR / "assets" / "fonts" / "Birthstone-Regular.ttf"
TITLE_FONT_PATH = BASE_DIR / "assets" / "fonts" / "LibreBaskerville-Italic.ttf"

TEMPLATE_SIZE = (1536, 1024)

# --- Name placement (pixels on the 1536x1024 template) ---
NAME_CENTER_X = 766
NAME_BASELINE_Y = 500
NAME_MAX_WIDTH = 960
NAME_MAX_SIZE = 100
NAME_DESCENDER_LIMIT = 526  # lowest y the tails of Q, J, G may reach
NAME_MIN_SIZE = 44
NAME_COLOR = "#094B0B"
NAME_STROKE = 1

# --- Paper title placement ---
# Free band between "presented a paper titled" and "at the 3rd International..."
TITLE_CENTER_X = 766
TITLE_CENTER_Y = 589
TITLE_BAND_HEIGHT = 54
TITLE_MAX_WIDTH = 1000
TITLE_MAX_SIZE = 36
TITLE_MIN_SIZE = 18
TITLE_MAX_LINES = 2
TITLE_LINE_SPACING = 1.2
TITLE_COLOR = "#051258"
TITLE_WEIGHT = 700  # Libre Baskerville Italic is a variable font: 400 regular ... 700 bold

# --- QR placement (bottom-left pocket, clear of the gold border and signatures) ---
QR_LEFT = 62  # x of the QR's left edge
QR_BOTTOM = 990  # y of the QR's bottom edge (gold border sits at ~1003)
QR_TARGET_SIZE = 130  # approx. px, including its white quiet zone
QR_BORDER_MODULES = 2  # white quiet zone, in QR modules

OUTPUT_DIR = BASE_DIR / "pdf_uploads" / "presentation_2026"


def _fit_name_font(draw: ImageDraw.ImageDraw, text: str) -> ImageFont.FreeTypeFont:
    """Largest Birthstone size (down to NAME_MIN_SIZE) that fits NAME_MAX_WIDTH."""
    size = NAME_MAX_SIZE
    while True:
        font = ImageFont.truetype(NAME_FONT_PATH, size)
        if draw.textlength(text, font=font) <= NAME_MAX_WIDTH or size <= NAME_MIN_SIZE:
            return font
        size -= 2


def _name_baseline(font: ImageFont.FreeTypeFont) -> int:
    """Sit on the line, but keep tails (Q, J, G) clear of the text below."""
    descent = font.getbbox("ABCDEFGHIJKLMNOPQRSTUVWXYZ.-", anchor="ls", stroke_width=NAME_STROKE)[3]
    return min(NAME_BASELINE_Y, NAME_DESCENDER_LIMIT - descent)


def _title_font(size: int) -> ImageFont.FreeTypeFont:
    # BASIC layout keeps normal word spacing at bold weight (RAQM squeezes the gaps)
    font = ImageFont.truetype(TITLE_FONT_PATH, size, layout_engine=ImageFont.Layout.BASIC)
    try:
        font.set_variation_by_axes([TITLE_WEIGHT])
    except (AttributeError, OSError):
        logger.warning("Title font has no weight axis; using its default weight.")
    return font


def _wrap(draw: ImageDraw.ImageDraw, text: str, font, max_width: int) -> list[str]:
    lines: list[str] = []
    current = ""
    for word in text.split():
        trial = f"{current} {word}".strip()
        if not current or draw.textlength(trial, font=font) <= max_width:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def _fits(draw, lines, font, size) -> bool:
    return (
        len(lines) <= TITLE_MAX_LINES
        and len(lines) * int(size * TITLE_LINE_SPACING) <= TITLE_BAND_HEIGHT
        and all(draw.textlength(line, font=font) <= TITLE_MAX_WIDTH for line in lines)
    )


def _fit_title(draw: ImageDraw.ImageDraw, text: str):
    """Biggest size where the title fits the band: one line if possible, else two."""
    for size in range(TITLE_MAX_SIZE, TITLE_MIN_SIZE - 1, -2):
        font = _title_font(size)
        lines = _wrap(draw, text, font, TITLE_MAX_WIDTH)
        if _fits(draw, lines, font, size):
            return font, lines, int(size * TITLE_LINE_SPACING)

    # Still too long at the smallest size: keep two lines and end with an ellipsis.
    logger.warning("Paper title too long, truncating: %s", text)
    size = TITLE_MIN_SIZE
    font = _title_font(size)
    lines = _wrap(draw, text, font, TITLE_MAX_WIDTH)[:TITLE_MAX_LINES]
    if not lines:
        raise ValueError("Paper title could not be rendered.")
    last = lines[-1].rstrip("\u201d")
    ending = "\u2026\u201d"
    while last and draw.textlength(last + ending, font=font) > TITLE_MAX_WIDTH:
        last = last[:-1].rstrip()
    lines[-1] = last + ending
    return font, lines, int(size * TITLE_LINE_SPACING)


def _clean_title(raw: str) -> str:
    """Strip quotes the sender may have added, then add proper curly quotes."""
    title = " ".join(raw.split()).strip("\"'\u201c\u201d\u2018\u2019")
    return f"\u201c{title}\u201d"



def render_certificate(data: dict[str, Any], verify_url: str | None = None) -> Image.Image:
    name = " ".join(str(data.get("name") or "").split()).upper()
    raw_title = str(data.get("paper_title") or "").strip()
    if not name:
        raise ValueError("Missing required field: 'name'")
    if not raw_title:
        raise ValueError("Missing required field: 'paper_title'")
    if not TEMPLATE_PATH.exists():
        raise FileNotFoundError(f"Certificate template not found: {TEMPLATE_PATH}")

    with Image.open(TEMPLATE_PATH) as source:
        img = source.convert("RGB")
    if img.size != TEMPLATE_SIZE:
        raise ValueError(f"Template must be {TEMPLATE_SIZE}, got {img.size}")

    draw = ImageDraw.Draw(img)

    # Name
    name_font = _fit_name_font(draw, name)
    draw.text(
        (NAME_CENTER_X, _name_baseline(name_font)),
        name,
        font=name_font,
        fill=NAME_COLOR,
        stroke_width=NAME_STROKE,
        stroke_fill=NAME_COLOR,
        anchor="ms",  # middle of the text, sitting on the baseline
    )

    # Paper title
    title_font, lines, line_h = _fit_title(draw, _clean_title(raw_title))
    top = TITLE_CENTER_Y - (len(lines) * line_h) / 2
    for i, line in enumerate(lines):
        draw.text(
            (TITLE_CENTER_X, top + (i + 0.5) * line_h),
            line,
            font=title_font,
            fill=TITLE_COLOR,
            anchor="mm",  # centered on this line's slot
        )

    
    # QR code (bottom-left)
    if verify_url:
        qr_buffer = generate_qr_image(
            verify_url,
            target_size=QR_TARGET_SIZE,
            border=QR_BORDER_MODULES,
        )

        qr_buffer.seek(0)

        with Image.open(qr_buffer) as qr_image:
            qr_height = qr_image.height

        qr_buffer.seek(0)

        add_qr_to_template(
            main=img,
            sub=qr_buffer,
            x_pos=QR_LEFT,
            y_pos=QR_BOTTOM - qr_height,
        )

    return img



def custom_task(data: dict[str, Any]) -> str:
    name = " ".join(str(data.get("name") or "").split())
    paper_title = str(data.get("paper_title") or "").strip()
    email = data.get("email")

    if not name:
        raise ValueError("Missing required field: 'name'")
    if not paper_title:
        raise ValueError("Missing required field: 'paper_title'")
    if not email:
        raise ValueError("Missing required field: 'email'")

    # Generate certificate verification credentials
    key = str(config("CERT_AUTH_KEY", "CERT_AUTH_KEY")).encode()

    raw_string = "".join(
        [str(uuid.uuid4()) for _ in range(2)]
    ).replace("-", random.choice(list(string.ascii_letters)))

    message = raw_string[:10].encode()
    hmac_key = hmac.new(key, message, hashlib.sha256).hexdigest()

    certificate_url = str(config("CERTIFICATE_URL"))
    verify_url = (
        f"{certificate_url}?key={message.decode()}&hmac={hmac_key}"
    )

    # Render certificate with name, paper title and QR code
    img = render_certificate(data, verify_url=verify_url)



    # Generate PDF using the same Pillow mechanism as conference.py
    output_path_pdf = OUTPUT_DIR / (
        f"{name.replace(' ', '_')}_certificate.pdf"
    )
    output_path_pdf.parent.mkdir(parents=True, exist_ok=True)

    img.save(output_path_pdf, "PDF", resolution=100.0)

    # Upload PDF through the existing API integration
    create_certification(
        "2026 Presentation Certificate",
        output_path_pdf,
        message,
        hmac_key,
        name,
        email,
    )

    return str(output_path_pdf)



def create_presentation_certificate(app: Celery) -> Callable:
    @app.task(
        bind=True,
        name="certification.presentation_2026",
        autoretry_for=(Exception,),
        dont_autoretry_for=(ValueError, FileNotFoundError),
        retry_backoff=True,
        retry_jitter=True,
        max_retries=5,
        acks_late=True,
        reject_on_worker_lost=True,
    )
    def create_certificates(self, **kwargs):
        logger.info("Presentation certificate requested for: %s", kwargs.get("name"))
        try:
            path = custom_task(kwargs)
            logger.info("Presentation certificate created for %s: %s", kwargs.get("name"), path)
        except Exception as e:
            logger.error("Failed for %s: %s", kwargs.get("name"), e, exc_info=True)
            raise

    return create_certificates