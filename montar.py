"""Recebe o roteiro do n8n e monta o Short. Uso: python montar.py ROTEIRO_EM_BASE64"""
import base64
import json
import subprocess
import sys
import time
import wave
from pathlib import Path

AQUI = Path(__file__).parent
VOZ = AQUI / "pt_BR-faber-medium.onnx"
PALAVRAS_POR_LEGENDA = 4

roteiro = json.loads(base64.b64decode(sys.argv[1]))
fotos = sorted((AQUI / "fotos").glob("*.[jp][pn]g"))
if not fotos:
    sys.exit("Coloque pelo menos uma imagem na pasta fotos.")
pasta = AQUI / "prontos" / time.strftime("%Y%m%d-%H%M%S")
pasta.mkdir(parents=True)


def rodar(*comando, **opcoes):
    subprocess.run([str(c) for c in comando], check=True, **opcoes)


def hora(s):
    return f"{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}"


# 1. Uma narração por cena. O tamanho do áudio diz quanto a cena dura.
legendas, partes, agora = [], [], 0.0
for n, cena in enumerate(roteiro["cenas"]):
    audio = pasta / f"cena{n}.wav"
    rodar(sys.executable, "-m", "piper", "-m", VOZ, "-f", audio, input=cena["fala"].encode())
    with wave.open(str(audio)) as w:
        dura = w.getnframes() / w.getframerate() + 0.25

    # 2. A legenda anda de quatro em quatro palavras, no tempo da fala.
    palavras = cena["fala"].split()
    grupos = [" ".join(palavras[i:i + PALAVRAS_POR_LEGENDA])
              for i in range(0, len(palavras), PALAVRAS_POR_LEGENDA)]
    inicio, letras = agora, sum(map(len, grupos))
    for grupo in grupos:
        fim = inicio + (dura - 0.25) * len(grupo) / letras
        legendas.append(f"Dialogue: 0,{hora(inicio)},{hora(fim)},L,,0,0,0,,{grupo}")
        inicio = fim

    # 3. Uma foto por cena, com zoom devagar.
    video = pasta / f"cena{n}.mp4"
    quadros = round(dura * 30)
    rodar("ffmpeg", "-v", "error", "-i", fotos[n % len(fotos)], "-i", audio, "-filter_complex",
          "[0]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
          "boxblur=40,eq=brightness=-0.2[fundo];"
          "[b]scale=2160:2160:force_original_aspect_ratio=increase,crop=2160:2160,"
          f"zoompan=z='1+0.12*on/{quadros}':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2':d={quadros}"
          ":s=1080x1080:fps=30[foto];[fundo][foto]overlay=0:330,format=yuv420p[v]",
          "-map", "[v]", "-map", "1:a", "-af", "apad", "-t", f"{quadros / 30:.3f}",
          "-c:v", "libx264", "-preset", "veryfast", "-ar", "48000", video)
    partes.append(video)
    agora += quadros / 30

# 4. Junta as cenas e escreve a legenda por cima.
(pasta / "lista.txt").write_text("".join(f"file '{p.name}'\n" for p in partes))
(pasta / "legenda.ass").write_text(f"""[Script Info]
PlayResX: 1080
PlayResY: 1920
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,Bold,BorderStyle,Outline,Alignment,MarginL,MarginR,MarginV
Style: L,Inter,84,&H0000C4F5,&H00000000,-1,1,7,2,70,70,330
Style: T,Inter,66,&H00FFFFFF,&H00000000,-1,1,5,8,70,70,130
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
Dialogue: 0,0:00:00.00,{hora(agora)},T,,0,0,0,,{roteiro["titulo"]}
""" + "\n".join(legendas) + "\n", encoding="utf-8")
rodar("ffmpeg", "-v", "error", "-f", "concat", "-i", "lista.txt", "-vf", "ass=legenda.ass",
      "-af", "loudnorm=I=-14:TP=-1.5", "-ar", "48000", "-c:v", "libx264", "-preset", "veryfast",
      "-movflags", "+faststart", "short.mp4", cwd=pasta)
print(json.dumps({"video": str(pasta / "short.mp4"), "segundos": round(agora, 1)}))
