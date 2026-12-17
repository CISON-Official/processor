
#!/usr/bin/env python3

from io import BytesIO

import segno
from PIL import Image


def generate_qr_image(
    url: str,
    scale: int = 8,
    target_size: int | None = None,
    border: int = 4,
) -> BytesIO:
    """
    Generate a sharp QR code and return it as PNG bytes.

    Args:
        url: Verification URL.
        scale: QR pixel scale when target_size is not specified.
        target_size: Approximate desired image size in pixels.
        border: White quiet-zone width in QR modules.
    """
    qr = segno.make(url, error="L", boost_error=False)

    if target_size is not None:
        modules = qr.symbol_size(scale=1, border=border)[0]
        scale = max(2, round(target_size / modules))

    buffer = BytesIO()

    qr.save(
        buffer,
        kind="png",
        scale=scale,
        border=border,
    )

    buffer.seek(0)
    return buffer


def add_qr_to_template(
    main: Image.Image,
    sub: BytesIO,
    x_pos: int,
    y_pos: int,
    qr_size: tuple | None = None,
) -> Image.Image:
    """
    Place a QR code onto a certificate template.

    If qr_size is provided, resize the QR code.
    Otherwise, preserve its original sharp dimensions.
    """

    qr = Image.open(sub).convert("RGBA")

    if qr_size is not None:
        qr = qr.resize(qr_size, Image.Resampling.NEAREST)

    main.paste(qr, (x_pos, y_pos), qr)

    return main
