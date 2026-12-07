# caramelo-compressor-backend

**Compressor de PDF · Backend**

API em Python que reduz o tamanho de PDFs até um limite em KB, mantendo a maior qualidade possível. Roda inteiramente na sua máquina: nenhum arquivo é enviado para fora.

Parte do monorepo [caramelo-compressor](../README.md), da comunidade **getcaramelo.dev**. O frontend fica em [`../caramelo-compressor-frontend`](../caramelo-compressor-frontend/README.md).

## Como funciona

1. **Sem perda:** limpa objetos não usados, recomprime os streams internos e reduz as fontes aos caracteres usados.
2. **Com perda, só se precisar:** recomprime as imagens com qualidade JPEG e resolução cada vez menores (de 85/200 dpi até 30/60 dpi) e para no **primeiro nível que cabe no alvo**.
3. Se nenhum nível chegar ao alvo, devolve o menor resultado obtido e avisa.

A redução vem quase toda das imagens. PDFs só de texto ou vetores encolhem pouco.

## Requisitos

- Python 3.10 ou superior

## Instalação

```powershell
cd caramelo-compressor-backend
python -m pip install -r requirements.txt
```

## Rodando a API

```powershell
python -m uvicorn api:app --port 8000
```

- API: `http://localhost:8000`
- Documentação interativa (Swagger): `http://localhost:8000/docs`

Use `--reload` durante o desenvolvimento para reiniciar a cada alteração.

## Endpoints

### `GET /api/health`

Retorna `{"status": "ok"}`.

### `POST /api/comprimir`

`multipart/form-data` com os campos:

| Campo     | Tipo    | Padrão | Descrição                         |
|-----------|---------|--------|-----------------------------------|
| `arquivo` | arquivo | —      | O PDF a comprimir (até 200 MB)    |
| `alvo_kb` | inteiro | `2000` | Tamanho máximo desejado, em KB (mínimo 10) |

A resposta é o PDF comprimido (`application/pdf`), com estes cabeçalhos:

| Cabeçalho            | Conteúdo                                   |
|----------------------|--------------------------------------------|
| `X-Tamanho-Original` | Tamanho de entrada, em bytes               |
| `X-Tamanho-Final`    | Tamanho de saída, em bytes                 |
| `X-Alvo-Atingido`    | `true` ou `false`                          |
| `X-Tentativas`       | Quantos níveis de compressão foram testados |

Erros voltam como JSON `{"detail": "..."}`: `400` (alvo ou arquivo inválido), `413` (arquivo grande demais) e `422` (não é PDF ou tem senha).

Exemplo:

```powershell
curl.exe -F "arquivo=@relatorio.pdf" -F alvo_kb=2000 http://localhost:8000/api/comprimir -o relatorio_comprimido.pdf
```

## Linha de comando (sem API)

O mesmo compressor pode ser usado direto no terminal:

```powershell
python comprimir_pdf.py "C:\caminho\arquivo.pdf"              # alvo de 2000 KB
python comprimir_pdf.py "C:\caminho\arquivo.pdf" --alvo 1500  # outro alvo
python comprimir_pdf.py                                       # abre janela para escolher o arquivo
```

O resultado é salvo como `<nome>_comprimido.pdf` ao lado do original. No Windows, também dá para arrastar um PDF sobre o `comprimir_pdf.bat`.

## Estrutura

```
caramelo-compressor-backend/
├── api.py              # API FastAPI (rotas, validação, CORS)
├── compressor.py       # Núcleo da compressão (PyMuPDF)
├── comprimir_pdf.py    # Interface de linha de comando
├── comprimir_pdf.bat   # Atalho de arrastar e soltar no Windows
├── tests/              # Testes (pytest)
├── Dockerfile
├── requirements.txt
└── requirements-dev.txt
```

## Configuração

- **CORS:** liberado para `http://localhost:4200`, a porta padrão do frontend. Para outra origem, edite `allow_origins` em `api.py`.
- **Limite de upload:** `LIMITE_UPLOAD` em `api.py` (200 MB).
- **Níveis de compressão:** lista `NIVEIS` em `compressor.py`.

## Testes

```powershell
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

## Docker

```powershell
docker build -t caramelo-compressor-backend .
docker run --rm -p 8000:8000 caramelo-compressor-backend
```

Para subir junto com o frontend, use o `docker compose up` na raiz do monorepo.

## Licença

[GNU AGPL-3.0](../LICENSE), a mesma do PyMuPDF, que este projeto usa.
