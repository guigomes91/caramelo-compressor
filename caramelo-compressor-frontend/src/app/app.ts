import { HttpErrorResponse } from '@angular/common/http';
import { Component, computed, inject, signal } from '@angular/core';
import { CompressorService, ResultadoCompressao } from './compressor.service';
import { REPOSITORIO_URL } from './projeto';

type Etapa = 'escolher' | 'configurar' | 'comprimindo' | 'pronto' | 'erro';

@Component({
  selector: 'app-root',
  templateUrl: './app.html',
})
export class App {
  private readonly compressor = inject(CompressorService);

  readonly presets = [500, 1000, 2000, 5000];
  readonly repositorioUrl = REPOSITORIO_URL;

  readonly etapa = signal<Etapa>('escolher');
  readonly arquivo = signal<File | null>(null);
  readonly alvoKb = signal(2000);
  readonly arrastando = signal(false);
  readonly progressoUpload = signal(0);
  readonly processando = signal(false);
  readonly resultado = signal<ResultadoCompressao | null>(null);
  readonly erro = signal('');

  readonly tamanhoKb = computed(() => (this.arquivo()?.size ?? 0) / 1024);
  readonly jaCabe = computed(() => this.arquivo() !== null && this.tamanhoKb() <= this.alvoKb());
  readonly alvoValido = computed(() => this.alvoKb() >= 10);

  readonly reducao = computed(() => {
    const r = this.resultado();
    return r ? Math.round(100 * (1 - r.tamanhoFinal / r.tamanhoOriginal)) : 0;
  });
  readonly larguraFinal = computed(() => {
    const r = this.resultado();
    return r ? Math.max(3, (100 * r.tamanhoFinal) / r.tamanhoOriginal) : 100;
  });
  readonly passoAtual = computed(() => {
    const e = this.etapa();
    return e === 'escolher' ? 1 : e === 'configurar' || e === 'comprimindo' ? 2 : 3;
  });

  private urlDownload: string | null = null;

  onDragOver(ev: DragEvent): void {
    ev.preventDefault();
    this.arrastando.set(true);
  }

  onDragLeave(): void {
    this.arrastando.set(false);
  }

  onDrop(ev: DragEvent): void {
    ev.preventDefault();
    this.arrastando.set(false);
    const f = ev.dataTransfer?.files?.[0];
    if (f) this.selecionar(f);
  }

  onInput(ev: Event): void {
    const input = ev.target as HTMLInputElement;
    const f = input.files?.[0];
    if (f) this.selecionar(f);
    input.value = '';
  }

  definirAlvo(valor: string | number): void {
    const n = Math.round(Number(valor));
    this.alvoKb.set(Number.isFinite(n) ? n : 0);
  }

  comprimir(): void {
    const f = this.arquivo();
    if (!f || !this.alvoValido()) return;

    this.etapa.set('comprimindo');
    this.progressoUpload.set(0);
    this.processando.set(false);

    this.compressor.comprimir(f, this.alvoKb()).subscribe({
      next: (ev) => {
        if (ev.tipo === 'upload') this.progressoUpload.set(ev.progresso);
        else if (ev.tipo === 'processando') {
          this.progressoUpload.set(100);
          this.processando.set(true);
        } else {
          this.liberarUrl();
          this.resultado.set(ev.resultado);
          this.etapa.set('pronto');
        }
      },
      error: (e: unknown) => this.falhar(e),
    });
  }

  baixar(): void {
    const r = this.resultado();
    if (!r) return;
    this.urlDownload ??= URL.createObjectURL(r.blob);
    const a = document.createElement('a');
    a.href = this.urlDownload;
    a.download = r.nomeArquivo;
    a.click();
  }

  recomecar(): void {
    this.liberarUrl();
    this.arquivo.set(null);
    this.resultado.set(null);
    this.erro.set('');
    this.etapa.set('escolher');
  }

  ajustarAlvo(): void {
    this.liberarUrl();
    this.resultado.set(null);
    this.etapa.set('configurar');
  }

  formatar(bytes: number): string {
    // Até 10 MB mostra em KB, a mesma unidade do campo de tamanho-alvo.
    if (bytes >= 10 * 1024 * 1024) return (bytes / 1024 / 1024).toLocaleString('pt-BR', { maximumFractionDigits: 2 }) + ' MB';
    return Math.round(bytes / 1024).toLocaleString('pt-BR') + ' KB';
  }

  private selecionar(f: File): void {
    const ehPdf = f.type === 'application/pdf' || f.name.toLowerCase().endsWith('.pdf');
    if (!ehPdf) {
      this.erro.set('Esse arquivo não é um PDF. Escolha um arquivo .pdf.');
      this.etapa.set('erro');
      return;
    }
    this.arquivo.set(f);
    this.erro.set('');
    this.etapa.set('configurar');
  }

  private async falhar(e: unknown): Promise<void> {
    let msg = 'Algo deu errado ao comprimir o arquivo.';
    if (e instanceof HttpErrorResponse) {
      if (e.status === 0) {
        msg = 'Não consegui falar com o backend. Ele está rodando em http://localhost:8000?';
      } else if (e.error instanceof Blob) {
        try {
          const corpo = JSON.parse(await e.error.text());
          if (typeof corpo?.detail === 'string') msg = corpo.detail;
        } catch {
          /* mantém a mensagem padrão */
        }
      }
    }
    this.erro.set(msg);
    this.etapa.set('erro');
  }

  private liberarUrl(): void {
    if (this.urlDownload) URL.revokeObjectURL(this.urlDownload);
    this.urlDownload = null;
  }
}
