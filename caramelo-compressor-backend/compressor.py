"""Núcleo do compressor de PDF, usado pela CLI e pela API."""
from dataclasses import dataclass, field

import pymupdf

# (qualidade JPEG, DPI alvo), do mais suave ao mais agressivo
NIVEIS = [
    (85, 200), (80, 170), (75, 150), (70, 130), (65, 120),
    (60, 110), (55, 100), (50, 96), (45, 85), (40, 72),
    (35, 72), (30, 60),
]


@dataclass
class Tentativa:
    descricao: str
    tamanho: int


@dataclass
class Resultado:
    dados: bytes
    tamanho_original: int
    tamanho_final: int
    alvo: int
    tentativas: list[Tentativa] = field(default_factory=list)

    @property
    def alvo_atingido(self) -> bool:
        return self.tamanho_final <= self.alvo

    @property
    def reduziu(self) -> bool:
        return self.tamanho_final < self.tamanho_original


class PdfInvalido(ValueError):
    pass


def _salvar_em_bytes(doc: "pymupdf.Document") -> bytes:
    return doc.tobytes(garbage=4, deflate=True, deflate_images=True,
                       deflate_fonts=True, clean=True, use_objstms=True)


def _abrir(original: bytes) -> "pymupdf.Document":
    try:
        doc = pymupdf.open(stream=original, filetype="pdf")
    except Exception as e:
        raise PdfInvalido("O arquivo não é um PDF válido.") from e
    if doc.needs_pass:
        doc.close()
        raise PdfInvalido("PDF protegido por senha não é suportado.")
    return doc


def comprimir_bytes(original: bytes, alvo_kb: int) -> Resultado:
    """Comprime o PDF até ficar <= alvo_kb, com a maior qualidade possível.

    Primeiro tenta sem perda; depois recomprime as imagens nível a nível e
    para no primeiro que atinge o alvo. Se nenhum atingir, devolve o menor.
    """
    alvo = alvo_kb * 1024
    tentativas: list[Tentativa] = []

    doc = _abrir(original)
    doc.subset_fonts()
    melhor = _salvar_em_bytes(doc)
    doc.close()
    tentativas.append(Tentativa("sem perda", len(melhor)))

    if len(melhor) > alvo:
        for qualidade, dpi in NIVEIS:
            doc = _abrir(original)
            doc.subset_fonts()
            doc.rewrite_images(dpi_threshold=dpi + 10, dpi_target=dpi,
                               quality=qualidade, lossy=True, lossless=True)
            dados = _salvar_em_bytes(doc)
            doc.close()
            tentativas.append(Tentativa(f"qualidade {qualidade}, {dpi} dpi", len(dados)))
            if len(dados) < len(melhor):
                melhor = dados
            if len(dados) <= alvo:
                break

    if len(melhor) >= len(original):
        melhor = original

    return Resultado(dados=melhor, tamanho_original=len(original),
                     tamanho_final=len(melhor), alvo=alvo, tentativas=tentativas)
