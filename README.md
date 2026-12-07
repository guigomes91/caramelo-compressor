# caramelo-compressor

Compressor de PDF que roda **na sua máquina**. Você escolhe o arquivo, diz o tamanho máximo (por exemplo, 2.000 KB) e baixa o resultado com a melhor qualidade que cabe no limite. Nenhum arquivo sai do seu computador.

Um projeto da comunidade [getcaramelo.dev](https://getcaramelo.dev).

![Tela do caramelo-compressor mostrando um PDF de 2.830 KB reduzido para 1.239 KB](docs/tela.jpg)

## Por que usar

- **Privacidade:** contratos, documentos pessoais e relatórios não passam por sites de terceiros.
- **Tamanho exato:** você define o limite em KB, ótimo para formulários com teto de upload.
- **Qualidade primeiro:** tenta comprimir sem perda antes; só reduz as imagens se for preciso, e para no primeiro nível que cabe.

## Começando

### Com Docker (mais simples)

```bash
docker compose up --build
```

Abra `http://localhost:8080`.

### Sem Docker

Requisitos: Python 3.10+ e Node.js 22.22+ ou 24.15+.

```bash
# Terminal 1: backend
cd caramelo-compressor-backend
python -m pip install -r requirements.txt
python -m uvicorn api:app --port 8000

# Terminal 2: frontend
cd caramelo-compressor-frontend
npm install
npm start
```

Abra `http://localhost:4200`.

### Só pelo terminal

```bash
cd caramelo-compressor-backend
python comprimir_pdf.py arquivo.pdf --alvo 2000
```

## Estrutura do monorepo

| Pasta | O que é |
|---|---|
| [`caramelo-compressor-backend`](caramelo-compressor-backend/README.md) | API em Python (FastAPI + PyMuPDF) e a ferramenta de linha de comando |
| [`caramelo-compressor-frontend`](caramelo-compressor-frontend/README.md) | Interface web em Angular 22 |
| `docker-compose.yml` | Sobe os dois com um comando |
| `.github/workflows/ci.yml` | Testes e build a cada push e pull request |

## Como a compressão funciona

1. **Sem perda:** remove objetos não usados, recomprime os streams internos e reduz as fontes aos caracteres usados.
2. **Com perda, só se precisar:** recomprime as imagens com qualidade e resolução cada vez menores, até caber no alvo.
3. Se nem o nível mais forte couber, entrega o menor arquivo possível e avisa.

A redução vem quase toda das imagens. PDFs só com texto encolhem pouco.

## Contribuindo

Issues e pull requests são bem-vindos. Veja o [CONTRIBUTING.md](CONTRIBUTING.md).

## Licença

[GNU AGPL-3.0](LICENSE). Você pode usar, estudar, modificar e redistribuir. Se oferecer uma versão modificada para outras pessoas pela rede, precisa disponibilizar o código-fonte dela sob a mesma licença.

O projeto usa o [PyMuPDF](https://github.com/pymupdf/PyMuPDF), também licenciado sob AGPL-3.0.
