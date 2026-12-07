@echo off
rem Arraste um PDF sobre este arquivo (ou dê duplo clique para escolher).
if "%~1"=="" (
    python "%~dp0comprimir_pdf.py"
) else (
    python "%~dp0comprimir_pdf.py" "%~1" --alvo 2000
    pause
)
