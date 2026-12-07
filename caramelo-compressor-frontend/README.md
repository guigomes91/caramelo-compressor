# caramelo-compressor-frontend

**Compressor de PDF · Frontend**

Interface web do compressor de PDF da **getcaramelo.dev**. Você escolhe o arquivo, define o tamanho máximo e baixa o resultado. O processamento é feito pelo backend local, então nada sai da sua máquina.

Feito com **Angular 22** (componentes standalone, signals, zoneless) e o design system da marca getcaramelo.dev.

Parte do monorepo [caramelo-compressor](../README.md). O backend fica em [`../caramelo-compressor-backend`](../caramelo-compressor-backend/README.md) e precisa estar rodando.

## Requisitos

- Node.js 22.22+ ou 24.15+ (testado com Node 24)
- Backend rodando em `http://localhost:8000`

## Instalação

```powershell
cd caramelo-compressor-frontend
npm install
```

## Rodando em desenvolvimento

Em um terminal, suba o backend:

```powershell
cd caramelo-compressor-backend
python -m uvicorn api:app --port 8000
```

Em outro, suba o frontend:

```powershell
cd caramelo-compressor-frontend
npm start
```

Abra `http://localhost:4200`. As chamadas para `/api` são redirecionadas ao backend pelo proxy do dev server ([`proxy.conf.json`](proxy.conf.json)), então não é preciso configurar URL.

## Como usar

1. **Escolha o PDF:** arraste o arquivo para a área tracejada ou clique nela.
2. **Defina o tamanho:** use um atalho (500, 1.000, 2.000 ou 5.000 KB) ou digite o valor. O padrão é 2.000 KB.
3. **Baixe o resultado:** a tela mostra o antes e depois e quanto o arquivo diminuiu. Se não couber no limite, ela avisa e entrega o menor tamanho possível.

Na tela de resultado também dá para mudar o tamanho e comprimir de novo, ou começar com outro arquivo.

## Scripts

| Comando         | O que faz                                    |
|-----------------|----------------------------------------------|
| `npm start`     | Dev server com recarga automática (porta 4200) |
| `npm run build` | Build de produção em `dist/caramelo-compressor-frontend`         |
| `npm test`      | Testes unitários (Vitest)                    |

## Estrutura

```
caramelo-compressor-frontend/
├── proxy.conf.json              # /api -> http://localhost:8000 (dev)
├── Dockerfile + nginx.conf      # Imagem de produção (nginx serve o app e encaminha /api)
├── public/favicon.svg           # Ícone da marca
└── src/
    ├── index.html
    ├── styles.scss              # Design system getcaramelo.dev (cores, tipografia, componentes)
    └── app/
        ├── app.ts               # Estado da tela (signals) e fluxo das etapas
        ├── app.html             # Template: escolher, configurar, comprimindo, pronto, erro
        ├── compressor.service.ts# Chamada à API com progresso de upload
        ├── projeto.ts           # URL do repositório (link de código-fonte no rodapé)
        └── app.spec.ts          # Testes
```

## Design system

| Uso                  | Cor       |
|----------------------|-----------|
| Fundo                | `#1C0E00` |
| Âmbar (marca, ações) | `#F5A623` |
| Creme (texto)        | `#FFF3E0` |
| Painel               | `#2A1A08` |
| Texto secundário     | `#C9A87A` |
| Destaque             | `#3A2510` |
| Sucesso              | `#8FD18C` |
| Erro                 | `#E08A8A` |

As variáveis ficam no topo de [`src/styles.scss`](src/styles.scss).

## Produção

`npm run build` gera arquivos estáticos em `dist/caramelo-compressor-frontend/browser`. Sirva-os atrás de um servidor que encaminhe `/api` para o backend, ou ajuste o CORS em `caramelo-compressor-backend/api.py` para a origem usada.

O jeito mais simples é o Docker: na raiz do monorepo, `docker compose up --build` sobe o nginx com o app em `http://localhost:8080`, já encaminhando `/api` ao backend.

## Licença

[GNU AGPL-3.0](../LICENSE). O rodapé do app tem um link para o código-fonte, como a licença pede para quem oferece o software pela rede. Se publicar um fork, troque a URL em [`src/app/projeto.ts`](src/app/projeto.ts).
