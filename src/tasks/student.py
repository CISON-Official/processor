#!/usr/bin/env python3
import hashlib
import hmac
import random
import string
import uuid
from pathlib import Path
from typing import Any, Callable
from datetime import datetime, timezone

from celery import Celery
from celery.utils.log import get_task_logger
from decouple import config
from PIL import Image, ImageDraw, ImageFont

from src.api_caller import create_certification
from src.qr_generator import add_qr_to_template, generate_qr_image

BASE_DIR = Path(__file__).resolve().parent.parent.parent
logger = get_task_logger(__name__)

STUDENT_CERTIFICATE_NAME = "Student Membership Certificate"
STUDENT_TEMPLATE = BASE_DIR / Path("assets/media/student_certificate_template.png")
OUTPUT_DIR = Path("pdf_uploads/student_certificates")


def _resolve_font(name: str, size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    fonts_dir = BASE_DIR / "assets" / "fonts"
    normalized = "".join(ch for ch in name.lower() if ch.isalnum())

    if normalized and fonts_dir.exists():
        for font_path in fonts_dir.glob("*.ttf"):
            stem = "".join(ch for ch in font_path.stem.lower() if ch.isalnum())
            if normalized in stem:
                try:
                    return ImageFont.truetype(font_path, size)
                except OSError:
                    break

    try:
        return ImageFont.truetype(fonts_dir / "Birthstone-Regular.ttf", size)
    except OSError:
        logger.warning("Birthstone-Regular.ttf not found, using default font.")
        return ImageFont.load_default(size)


def _certificate_keys(data: dict[str, Any]) -> tuple[bytes, str]:
    cert_key = str(data.get("cert_key") or "").strip()
    cert_hmac = str(data.get("cert_hmac") or "").strip()

    if cert_key and cert_hmac:
        return cert_key.encode(), cert_hmac

    key = str(config("CERT_AUTH_KEY", "CERT_AUTH_KEY")).encode()
    message = (
        "".join([str(uuid.uuid4()) for _ in range(2)])
        .replace("-", random.choice(list(string.ascii_letters)))
        .encode()
    )
    return message, hmac.new(key, message, hashlib.sha256).hexdigest()


def generate_student_certificate(data: dict[str, Any]) -> str:

    def add_custom(
        img: Image.Image,  # Add this parameter
        draw: ImageDraw.ImageDraw,
        font: ImageFont.FreeTypeFont | ImageFont.ImageFont,
        text: str,
        position: tuple[int, int],
        rotated: bool = False,
    ) -> None:
        if rotated:
            bbox = font.getbbox(text)
            text_width, text_height = bbox[2] - bbox[0], bbox[3] - bbox[1]
            text_image = Image.new(
                "RGBA", (int(text_width + 300), int(text_height + 30)), (0, 0, 0, 0)
            )
            draw_text = ImageDraw.Draw(text_image)
            draw_text.text(
                (0, 0), text=text, font=font, fill="black"
            )  # Also fixed this line
            rotated_text = text_image.rotate(90.0, expand=True)
            img.paste(rotated_text, position, rotated_text)  # Complete line 48
            return
        draw.text(position, text, "black", font, spacing=2)

    person_name = data.get("student_name") or data.get("name")

    if not person_name:
        raise ValueError("Missing required field: 'student_name'")

    email = data.get("student_email") or data.get("email")
    student_number = str(
        data.get("student_number") or data.get("member_id") or ""
    ).strip()
    certificate_id = data.get("id") or data.get("certificate_id")

    certificate_title = str(
        data.get("certificate_title") or STUDENT_CERTIFICATE_NAME
    ).strip()

    if not STUDENT_TEMPLATE.exists():
        raise FileNotFoundError(
            f"Student certificate template not found: {STUDENT_TEMPLATE}"
        )

    message, hmac_key = _certificate_keys(data)

    name = person_name.strip().upper()
    default_font_size = (
        130
        if len(name) <= 25
        else 110 if len(name) <= 35 else 90 if len(name) <= 45 else 70
    )
    font_size = int(config("CERTIFICATE_FONT_SIZE", default=default_font_size))
    font_color = str(config("CERTIFICATE_FONT_COLOR", default="#1A693D"))
    font_name = str(config("CERTIFICATE_FONT_NAME", default="Birthstone"))
    font = _resolve_font(font_name, font_size)

    output_path = OUTPUT_DIR / f"{person_name.replace(' ', '_')}_certificate.pdf"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    text_position = (130, 360)

    with Image.open(STUDENT_TEMPLATE) as img:
        img = img.convert("RGB")
        draw = ImageDraw.Draw(img)
        width, height = img.size

        stroke_width = 1
        stroke_fill = "#1A693D"

        # bbox = draw.textbbox((0, 0), name, font=font)
        # text_width = bbox[2] - bbox[0]
        # x = (width - text_width) / 2 - bbox[0]

        draw.text(
            text_position,
            name,
            font=font,
            fill="#1A693D",
            stroke_width=stroke_width,
            stroke_fill=stroke_fill,
        )

        small_font = ImageFont.load_default(15)
        current_date = data.get("current_date")
        if not current_date:
            current_date = datetime.now(timezone.utc).strftime("%d/%m/%Y")
        add_custom(img, draw, small_font, student_number, (107, 692))
        add_custom(
            img,
            draw,
            small_font,
            str(certificate_id).zfill(5),
            (410, 692),
        )
        add_custom(img, draw, small_font, current_date, (645, 692))  # Fo

        certificate_url = str(config("CERTIFICATE_URL"))
        url = f"{certificate_url}?key={message.decode()}&hmac={hmac_key}"
        qr = generate_qr_image(url)
        add_qr_to_template(img, qr, int(width * 0.82), int(height * 0.74), (120, 120))

        img.save(output_path, "PDF", resolution=100.0)

    create_certification(
        certificate_title,
        output_path,
        message,
        hmac_key,
        str(person_name),
        str(email) if email else "",
        is_main=True,
    )

    return str(output_path)


def create_student_certificate(app: Celery) -> Callable:
    logger = get_task_logger(__name__)
    logger.info("Student Certificate Task created")

    @app.task(
        bind=True,
        name="certification.student_certificate",
        autoretry_for=(Exception,),
        retry_backoff=True,
        retry_jitter=True,
        max_retries=5,
        acks_late=True,
        reject_on_worker_lost=True,
    )
    def create_certificates(self, **kwargs):
        logger.info("Performing Task")
        logger.info(f"Processing student certificate for: {kwargs.get('student_name')}")
        try:
            generate_student_certificate(kwargs)
            logger.info(
                f"Certificate created successfully for {kwargs.get('student_name')}"
            )
        except Exception as e:
            logger.error(f"Failed for {kwargs.get('student_name')}: {e}", exc_info=True)
            raise

    return create_certificates
