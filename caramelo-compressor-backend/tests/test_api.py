from fastapi.testclient import TestClient

from api import app

client = TestClient(app)


def test_health():
    assert client.get("/api/health").json() == {"status": "ok"}


def test_comprimir(pdf_com_imagens):
    alvo_kb = len(pdf_com_imagens) // 1024 // 2
    resp = client.post(
        "/api/comprimir",
        files={"arquivo": ("relatório.pdf", pdf_com_imagens, "application/pdf")},
        data={"alvo_kb": str(alvo_kb)},
    )
    assert resp.status_code == 200
    assert resp.headers["content-type"] == "application/pdf"
    assert resp.headers["x-alvo-atingido"] == "true"
    assert int(resp.headers["x-tamanho-final"]) == len(resp.content)
    assert "relat%C3%B3rio_comprimido.pdf" in resp.headers["content-disposition"]


def test_comprimir_rejeita_nao_pdf():
    resp = client.post("/api/comprimir", files={"arquivo": ("a.txt", b"oi", "text/plain")})
    assert resp.status_code == 422
    assert "PDF" in resp.json()["detail"]


def test_comprimir_rejeita_alvo_baixo(pdf_com_imagens):
    resp = client.post(
        "/api/comprimir",
        files={"arquivo": ("a.pdf", pdf_com_imagens, "application/pdf")},
        data={"alvo_kb": "5"},
    )
    assert resp.status_code == 400
