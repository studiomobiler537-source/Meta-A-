# FRAME STUDIO — instalação do motor local

## Arquitetura
- PWA: interface e biblioteca local de projetos.
- FastAPI: API local protegida por token.
- SQLite WAL: fila persistente, estado e recuperação.
- Worker independente: continua quando o navegador é fechado.
- ComfyUI: executa um workflow de vídeo local com os modelos instalados pelo usuário.
- FFmpeg: normaliza e une clipes MP4.

## Windows
1. Instale Python 3.11+.
2. Execute `./video_engine/install_windows.ps1`.
3. Copie o token criado em `video_engine/.env` para as configurações do FRAME STUDIO.
4. Instale e configure ComfyUI e um modelo compatível com sua GPU. Exporte um workflow usando o formato API.
5. Configure no .env o caminho do workflow, o ID do nó de prompt e, se desejar, os nós de imagem/vídeo.
6. Configure os nós de imagem/vídeo se o workflow os suportar.
7. Inicie ComfyUI e execute `video_engine/install_background_windows.ps1` para registrar a API e o worker como tarefas automáticas no login do Windows. Para iniciar manualmente, use `video_engine/run_windows.bat` e a API em outro terminal: `video_engine/.venv/Scripts/python.exe -m uvicorn server.main:app --host 127.0.0.1 --port 8001`.

A API escuta somente no computador local por padrão. Não abra a porta para a internet. O acesso por outro dispositivo exige uma configuração privada e segura.

## Uso e persistência
O script de tarefas agendadas mantém a API e o worker ativos mesmo depois que o navegador for fechado (desde que o usuário permaneça conectado). Para removê-los, execute `video_engine/remove_background_windows.ps1`. O computador precisa continuar ligado e acordado.\n\nA API grava os arquivos de referência em `video_engine/data/references/`, salva a tarefa no SQLite e devolve um ID. O worker busca a tarefa, envia o workflow ao ComfyUI e salva o MP4. A interface consulta o estado pela API. Fechar o app não interrompe o worker. Desligar/suspender o computador ou encerrar o worker interrompe o cálculo; a tarefa pendente pode ser retomada após reiniciar.

## Limites e compatibilidade
- Máximo 35 imagens; até 4 vídeos de referência; cada arquivo até 50 MB e total 200 MB.
- O adaptador consegue enviar a primeira imagem se o nó de imagem estiver configurado.
- Vídeos ficam salvos localmente; para usá-los dentro do workflow, configure um nó LoadVideo compatível e o diretório de entrada do ComfyUI.
- Duração, FPS e resolução precisam respeitar o modelo e a memória disponível.
- Nenhuma GPU é simulada. A instalação de CUDA/PyTorch depende do hardware detectado.
