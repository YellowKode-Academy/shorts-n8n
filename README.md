# Do tema ao Short, com n8n

Você escreve um tema e o que sabe sobre ele. O fluxo escreve o roteiro, grava a voz,
põe a legenda e entrega um vídeo vertical. Ele não publica nada: quem confere é você.

## O que precisa
- Node.js 24, Python 3 e ffmpeg
- Uma chave da API do Claude (paga por uso, separada da assinatura)

A voz e a montagem são de graça e rodam no seu computador.

## 1. Preparar a pasta
Baixe para a pasta `~/shorts` e entre nela:

    git clone https://github.com/YellowKode-Academy/shorts-n8n ~/shorts
    cd ~/shorts

    python3 -m venv .venv
    .venv/bin/pip install piper-tts
    .venv/bin/python -m piper.download_voices pt_BR-faber-medium

## 2. Ligar o n8n
O n8n vem com o passo que roda comandos desligado. Esta variável liga:

    NODES_EXCLUDE="[]" npx n8n

Faça isso só no seu computador. Num servidor aberto, quem entrar no n8n
consegue rodar qualquer comando na máquina.

## 3. Importar
No n8n, crie um fluxo, abra o menu dos três pontinhos e importe o `fluxo.json`.
No passo "Escreve o roteiro", crie uma credencial Header Auth:
nome `x-api-key`, valor igual à sua chave.

## 4. Suas imagens
Troque as imagens da pasta `fotos`. São cinco cenas, e elas entram na ordem do nome.
Use só imagem sua ou que você possa usar.

## No Windows
- Troque `.venv/bin/python` por `.venv\Scripts\python`.
- No passo "Monta o vídeo", o começo do comando fica `cd %USERPROFILE%\shorts && .venv\Scripts\python`.
- Ligue o n8n pelo PowerShell: `$env:NODES_EXCLUDE="[]"; npx n8n`
