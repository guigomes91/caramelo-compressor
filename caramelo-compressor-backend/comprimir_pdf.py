"""
Compressor de PDF local (linha de comando).

Uso:
    python comprimir_pdf.py arquivo.pdf              (alvo padrão: 2000 KB)
    python comprimir_pdf.py arquivo.pdf --alvo 1500  (alvo em KB)
    python comprimir_pdf.py                          (abre janela para escolher o arquivo)
"""
import argparse
import sys
from pathlib import Path

try:
    from compressor import PdfInvalido, comprimir_bytes
except ImportError:
    sys.exit("Falta a biblioteca PyMuPDF. Instale com:  python -m pip install -r requirements.txt")


def escolher_arquivo() -> Path | None:
    import tkinter as tk
    from tkinter import filedialog
    root = tk.Tk()
    root.withdraw()
    caminho = filedialog.askopenfilename(title="Escolha o PDF", filetypes=[("PDF", "*.pdf")])
    root.destroy()
    return Path(caminho) if caminho else None


def main() -> None:
    p = argparse.ArgumentParser(description="Compressor de PDF local")
    p.add_argument("pdf", nargs="?", help="arquivo PDF de entrada")
    p.add_argument("--alvo", type=int, default=2000, help="tamanho-alvo em KB (padrão 2000)")
    p.add_argument("--saida", help="arquivo de saída (padrão: <nome>_comprimido.pdf)")
    args = p.parse_args()

    entrada = Path(args.pdf) if args.pdf else escolher_arquivo()
    if not entrada:
        sys.exit("Nenhum arquivo escolhido.")
    if not entrada.is_file():
        sys.exit(f"Arquivo não encontrado: {entrada}")
    saida = Path(args.saida) if args.saida else entrada.with_name(f"{entrada.stem}_comprimido.pdf")

    print(f"Original: {entrada.stat().st_size / 1024:,.0f} KB  ->  alvo: {args.alvo:,} KB")
    try:
        r = comprimir_bytes(entrada.read_bytes(), args.alvo)
    except PdfInvalido as e:
        sys.exit(str(e))

    for t in r.tentativas:
        print(f"  {t.descricao}: {t.tamanho / 1024:,.0f} KB")

    if not r.reduziu:
        print("Não foi possível reduzir o arquivo; nada foi salvo.")
    else:
        saida.write_bytes(r.dados)
        reducao = 100 * (1 - r.tamanho_final / r.tamanho_original)
        status = "OK, alvo atingido" if r.alvo_atingido else "ATENÇÃO: alvo não atingido (melhor resultado salvo)"
        print(f"\n{status}: {r.tamanho_final / 1024:,.0f} KB ({reducao:.0f}% menor)")
        print(f"Salvo em: {saida}")

    if not args.pdf:  # aberto por duplo clique: não fechar a janela na hora
        input("\nPressione Enter para sair...")


if __name__ == "__main__":
    main()
