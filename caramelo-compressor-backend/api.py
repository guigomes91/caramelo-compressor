"""API HTTP do compressor de PDF. Rode com:  python -m uvicorn api:app --port 8000"""
from urllib.parse import quote

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.concurrency import run_in_threadpool
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response

from compressor import PdfInvalido, comprimir_bytes

LIMITE_UPLOAD = 200 * 1024 * 1024  # 200 MB

app = FastAPI(title="caramelo-compressor-backend", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200", "http://127.0.0.1:4200"],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
    expose_headers=["X-Tamanho-Original", "X-Tamanho-Final", "X-Alvo-Atingido",
                    "X-Tentativas", "Content-Disposition"],
)


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/api/comprimir")
async def comprimir(arquivo: UploadFile = File(...), alvo_kb: int = Form(2000)) -> Response:
    if alvo_kb < 10:
        raise HTTPException(400, "O tamanho-alvo precisa ser de pelo menos 10 KB.")

    original = await arquivo.read()
    if not original:
        raise HTTPException(400, "Arquivo vazio.")
    if len(original) > LIMITE_UPLOAD:
        raise HTTPException(413, "Arquivo maior que 200 MB.")

    try:
        r = await run_in_threadpool(comprimir_bytes, original, alvo_kb)
    except PdfInvalido as e:
        raise HTTPException(422, str(e)) from e

    nome = (arquivo.filename or "documento.pdf").rsplit(".", 1)[0] + "_comprimido.pdf"
    return Response(
        content=r.dados,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename*=UTF-8''{quote(nome)}",
            "X-Tamanho-Original": str(r.tamanho_original),
            "X-Tamanho-Final": str(r.tamanho_final),
            "X-Alvo-Atingido": "true" if r.alvo_atingido else "false",
            "X-Tentativas": str(len(r.tentativas)),
        },
    )
