import { HttpClient, HttpEvent, HttpEventType, HttpResponse } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable, filter, map } from 'rxjs';

export interface ResultadoCompressao {
  blob: Blob;
  nomeArquivo: string;
  tamanhoOriginal: number;
  tamanhoFinal: number;
  alvoAtingido: boolean;
}

export type EventoCompressao =
  | { tipo: 'upload'; progresso: number }
  | { tipo: 'processando' }
  | { tipo: 'concluido'; resultado: ResultadoCompressao };

@Injectable({ providedIn: 'root' })
export class CompressorService {
  private readonly http = inject(HttpClient);

  comprimir(arquivo: File, alvoKb: number): Observable<EventoCompressao> {
    const form = new FormData();
    form.append('arquivo', arquivo);
    form.append('alvo_kb', String(alvoKb));

    return this.http
      .post('/api/comprimir', form, {
        observe: 'events',
        reportProgress: true,
        responseType: 'blob',
      })
      .pipe(
        map((ev: HttpEvent<Blob>): EventoCompressao | null => {
          if (ev.type === HttpEventType.UploadProgress) {
            const total = ev.total ?? arquivo.size;
            const pct = Math.round((100 * ev.loaded) / total);
            return pct >= 100 ? { tipo: 'processando' } : { tipo: 'upload', progresso: pct };
          }
          if (ev instanceof HttpResponse) {
            return { tipo: 'concluido', resultado: this.lerResposta(ev, arquivo) };
          }
          return null;
        }),
        filter((ev): ev is EventoCompressao => ev !== null),
      );
  }

  private lerResposta(res: HttpResponse<Blob>, arquivo: File): ResultadoCompressao {
    const h = res.headers;
    const blob = res.body!;
    return {
      blob,
      nomeArquivo: arquivo.name.replace(/\.pdf$/i, '') + '_comprimido.pdf',
      tamanhoOriginal: Number(h.get('X-Tamanho-Original') ?? arquivo.size),
      tamanhoFinal: Number(h.get('X-Tamanho-Final') ?? blob.size),
      alvoAtingido: h.get('X-Alvo-Atingido') === 'true',
    };
  }
}
