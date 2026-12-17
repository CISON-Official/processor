#!/usr/bin/env python3
import hmac
import random
import string
import uuid
import hashlib
from pathlib import Path
from typing import Any, Callable

from celery import Celery
from decouple import config
from PIL import Image, ImageDraw, ImageFont
from celery.utils.log import get_task_logger

from src.api_caller import create_certification
from src.custom_draw import add_custom_text
from src.qr_generator import add_qr_to_template, generate_qr_image


BASE_DIR = Path(__file__).resolve().parent.parent.parent
logger = get_task_logger(__name__)

FELLOWSHIP_YEAR = 2026
FELLOWSHIP_NAME = f"{FELLOWSHIP_YEAR} Fellowship Certificate"
FELLOWSHIP_TEMPLATE = BASE_DIR / Path("assets/media/fellowship_certificates_template.png")
OUTPUT_DIR = Path(f"pdf_uploads/fellowship_{FELLOWSHIP_YEAR}")


def generate_2026_fellowship_certificate(data: dict[str, Any]) -> str:
    key = str(config("CERT_AUTH_KEY", "CERT_AUTH_KEY")).encode()
    message = (
        "".join([str(uuid.uuid4()) for _ in range(2)])
        .replace("-", random.choice(list(string.ascii_letters)))
        .encode()
    )
    hmac_key = hmac.new(key, message, hashlib.sha256).hexdigest()

    person_name = data.get("name")
    cert_id = data.get("fellowship_id")

    if not person_name:
        raise ValueError("Missing required field: 'name'")

    name_length = len(person_name)
    if name_length <= 30:
        font_size = 80
    elif name_length <= 40:
        font_size = 70
    elif name_length <= 50:
        font_size = 60
    else:
        font_size = 50

    try:
        font = ImageFont.truetype(
            BASE_DIR / Path("assets/fonts/Birthstone-Regular.ttf"), font_size
        )
    except OSError:
        font = ImageFont.load_default(font_size)
        logger.warning("Birthstone-Regular.ttf not found, using default font.")

    if not FELLOWSHIP_TEMPLATE.exists():
        raise FileNotFoundError(
            "Fellowship certificate template not found",
            f"{FELLOWSHIP_TEMPLATE}",
        )

    output_path = OUTPUT_DIR / f"{person_name.replace(' ', '_')}_certificate.pdf"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with Image.open(FELLOWSHIP_TEMPLATE) as img:
        img = img.convert("RGB")
        draw = ImageDraw.Draw(img)

        draw.text(
            (310, 430),
            person_name.strip().upper(),
            font=font,
            fill="#1A693D",
            stroke_width=1,
            stroke_fill="#1A693D",
        )

        small_font = ImageFont.load_default(15)
        add_custom_text(img, draw, small_font, f"ID: {cert_id}", (625, 845))

        certificate_url = str(config("CERTIFICATE_URL"))
        
        url = f"{certificate_url}?key={message.decode()}&hmac={hmac_key}"

        qr = generate_qr_image(url)
        add_qr_to_template(img, qr, 1202, 760, (150, 150))

        img.save(output_path, "PDF", resolution=100.0)

    create_certification(
        FELLOWSHIP_NAME,
        output_path,
        message,
        hmac_key,
        str(person_name),
        str(data.get("email")),
    )

    return str(output_path)


def create_fellowship_2026_certificate(app: Celery) -> Callable:

    logger = get_task_logger(__name__)
    logger.info("Fellowship Certificate Task created")

    @app.task(
        bind=True,
        name="certification.fellowship_certificate",
        autoretry_for=(Exception,),
        retry_backoff=True,
        retry_jitter=True,
        max_retries=5,
        acks_late=True,
        reject_on_worker_lost=True,
    )
    def create_certificates(self, **kwargs):
        logger.info("Performing Task")
        logger.info(
            f"Processing {FELLOWSHIP_YEAR} fellowship certificate for: "
            f"{kwargs.get('name')}"
        )
        try:
            generate_2026_fellowship_certificate(kwargs)
            logger.info(f"Certificate created successfully for {kwargs.get('name')}")
        except Exception as e:
            logger.error(f"Failed for {kwargs.get('name')}: {e}", exc_info=True)
            raise

    return create_certificates
