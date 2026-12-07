import { TestBed } from '@angular/core/testing';
import { provideHttpClient } from '@angular/common/http';
import { App } from './app';

describe('App', () => {
  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [App],
      providers: [provideHttpClient()],
    }).compileComponents();
  });

  it('começa na etapa de escolher o arquivo', async () => {
    const fixture = TestBed.createComponent(App);
    await fixture.whenStable();
    const el = fixture.nativeElement as HTMLElement;
    expect(el.querySelector('h1')?.textContent).toContain('mais leve');
    expect(el.querySelector('.dropzone')).toBeTruthy();
  });

  it('recusa arquivo que não é PDF', async () => {
    const fixture = TestBed.createComponent(App);
    const app = fixture.componentInstance;
    const input = { target: { files: [new File(['x'], 'foto.png', { type: 'image/png' })], value: '' } };
    app.onInput(input as unknown as Event);
    expect(app.etapa()).toBe('erro');
  });

  it('aceita PDF e vai para a configuração com alvo padrão de 2000 KB', async () => {
    const fixture = TestBed.createComponent(App);
    const app = fixture.componentInstance;
    const input = { target: { files: [new File(['%PDF'], 'doc.pdf', { type: 'application/pdf' })], value: '' } };
    app.onInput(input as unknown as Event);
    expect(app.etapa()).toBe('configurar');
    expect(app.alvoKb()).toBe(2000);
  });
});
