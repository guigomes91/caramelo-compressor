import random
import sys
from pathlib import Path

import pymupdf
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


@pytest.fixture(scope="session")
def pdf_com_imagens() -> bytes:
    """PDF de ~1 MB com imagens JPEG em alta qualidade, fácil de comprimir."""
    rnd = random.Random(42)
    doc = pymupdf.open()
    for p in range(2):
        page = doc.new_page()
        page.insert_text((50, 50), f"Página {p + 1}", fontsize=16)
        largura, altura = 800, 600
        amostras = bytes(
            v
            for y in range(altura)
            for x in range(largura)
            for v in ((x // 4 + y // 4) % 256, (x + rnd.randint(0, 25)) % 256, (y + rnd.randint(0, 25)) % 256)
        )
        pix = pymupdf.Pixmap(pymupdf.csRGB, largura, altura, amostras, False)
        page.insert_image(pymupdf.Rect(50, 80, 550, 455), stream=pix.tobytes("jpg", jpg_quality=95))
    dados = doc.tobytes()
    doc.close()
    return dados
