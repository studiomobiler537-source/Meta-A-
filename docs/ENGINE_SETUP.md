# FRAME STUDIO — Etapas 3 e 4: motor local e execução persistente

## O que foi criado
O motor fica isolado em `video-engine/`. A API e o worker compartilham uma fila SQLite com modo WAL. O worker é um processo independente do navegador, consulta a fila, registra progresso e recupera tarefas interrompidas após reinicialização. Apenas um render por vez é permitido inicialmente para evitar estouro de VRAM.

## Como funciona ao fechar o app
1. O PWA envia a tarefa para a API local.
2. A API grava a tarefa no banco persistente.
3. O worker independente lê a fila e processa.
4. Fechar o PWA/navegador não encerra o worker.
5. Ao reabrir, o app pode consultar o status pela API.
6. Se o computador desligar ou reiniciar, a fila permanece no SQLite; ao iniciar novamente, tarefas interrompidas voltam para a fila.

**Limite real:** isso não mantém o computador renderizando desligado, sem energia ou com o processo/serviço parado. Para renderização sem o app aberto, o computador precisa ficar ligado e sem entrar em suspensão.

## Hardware e RTX 4090
O diagnóstico consulta CPU, memória RAM, GPU NVIDIA, VRAM, driver, CUDA/PyTorch e FFmpeg. Não cria, simula nem reserva uma RTX 4090. O desempenho depende do modelo escolhido, resolução, duração, precisão, memória e hardware real. O pacote PyTorch/CUDA precisa ser instalado de acordo com o equipamento, portanto não é instalado automaticamente.

## Instalação inicial no Windows
- Python 3.11+ instalado.
- Execute `video-engine/install_windows.ps1` no PowerShell.
- Inicie `video-engine/run_windows.bat`.
- Em outro terminal, na raiz do repositório, inicie a API: `python -m uvicorn server.main:app --host 127.0.0.1 --port 8001`.

Para manter o worker após sair da conta, configure-o como serviço/tarefa agendada do Windows. O script incluído inicia o worker em terminal; ainda não registra serviço automaticamente.

## API local
- `GET /api/engine/health`: estado da API, fila e hardware.
- `POST /api/jobs`: salva nova tarefa na fila.
- `GET /api/jobs/{job_id}`: consulta progresso persistido.
- `GET /api/jobs`: lista tarefas recentes.

Por segurança, o servidor padrão escuta em `127.0.0.1`; não o exponha publicamente sem autenticação, autorização, limites de upload e HTTPS.

## Estado do modelo
O adapter está deliberadamente desativado. Ainda falta selecionar e integrar um modelo de vídeo real (por exemplo, uma versão compatível de Wan ou LTX), baixar os pesos oficiais, configurar PyTorch/CUDA, validar a VRAM e ligar a montagem MP4 com FFmpeg. Até isso acontecer, o motor não pode produzir vídeos e nunca marcará uma tarefa como concluída falsamente.
