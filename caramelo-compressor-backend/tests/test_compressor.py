import pytest

from compressor import PdfInvalido, comprimir_bytes


def test_atinge_alvo_e_reduz(pdf_com_imagens):
    alvo_kb = len(pdf_com_imagens) // 1024 // 2
    r = comprimir_bytes(pdf_com_imagens, alvo_kb)
    assert r.alvo_atingido
    assert r.tamanho_final <= alvo_kb * 1024
    assert r.tamanho_final == len(r.dados)
    assert r.dados.startswith(b"%PDF")


def test_alvo_folgado_nao_perde_qualidade(pdf_com_imagens):
    r = comprimir_bytes(pdf_com_imagens, 10_000)
    assert [t.descricao for t in r.tentativas] == ["sem perda"]


def test_rejeita_arquivo_que_nao_e_pdf():
    with pytest.raises(PdfInvalido):
        comprimir_bytes(b"isto nao e um pdf", 100)
