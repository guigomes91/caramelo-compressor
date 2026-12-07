# Contribuindo com o caramelo-compressor

Que bom que você quer ajudar! Issues e pull requests são bem-vindos.

## Antes de começar

- Para bugs, abra uma issue com o passo a passo para reproduzir e, se puder, um PDF de exemplo (sem dados pessoais).
- Para funcionalidades novas, abra uma issue antes do PR para conversarmos sobre a ideia.

## Ambiente de desenvolvimento

Requisitos: Python 3.10+ e Node.js 22.22+ ou 24.15+.

```bash
# Backend
cd caramelo-compressor-backend
python -m pip install -r requirements-dev.txt
python -m uvicorn api:app --port 8000 --reload

# Frontend (em outro terminal)
cd caramelo-compressor-frontend
npm install
npm start
```

Abra `http://localhost:4200`.

## Antes de abrir o PR

Rode os testes dos dois lados:

```bash
cd caramelo-compressor-backend && python -m pytest -q
cd caramelo-compressor-frontend && npm test -- --watch=false && npm run build
```

O CI roda os mesmos comandos e também o `docker compose build`.

## Diretrizes

- Textos da interface e mensagens de erro em português brasileiro, diretos e sem jargão.
- Mudou o contrato da API (`/api/comprimir` ou os cabeçalhos `X-*`)? Atualize backend, frontend e os READMEs no mesmo PR.
- Mantenha o processamento local: nenhum arquivo do usuário pode ser enviado para serviços externos.

## Licença

Ao contribuir, você concorda que sua contribuição será licenciada sob a [AGPL-3.0](LICENSE), a mesma licença do projeto.
