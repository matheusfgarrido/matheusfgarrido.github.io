#!/usr/bin/env python3
"""Publica um vídeo na seção CONTEÚDOS do site.

Uso (na raiz do repositório):
  python3 ferramentas/publicar_video.py VIDEO.mp4 --titulo "Título do vídeo" \
      [--tag "Biomecânica"] [--instagram URL_DO_POST] [--data AAAA-MM-DD] [--id slug]

O que faz:
  1. Converte para MP4 web leve (720x1280, H.264 + AAC, faststart) em videos/<id>.mp4
  2. Gera a capa em videos/<id>.jpg (frame de 1 s, ou --capa-seg)
  3. Adiciona (ou atualiza) a entrada em videos.json
Depois: git add videos videos.json && git commit && git push
"""
import argparse, datetime, json, os, re, subprocess, sys, unicodedata

def slug(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')[:60] or 'video'

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit('Erro ao rodar ffmpeg:\n' + r.stderr[-1500:])
    return r.stdout

ap = argparse.ArgumentParser()
ap.add_argument('arquivo'); ap.add_argument('--titulo', required=True)
ap.add_argument('--tag', default=''); ap.add_argument('--instagram', default='')
ap.add_argument('--data', default=datetime.date.today().isoformat())
ap.add_argument('--id', default=''); ap.add_argument('--capa-seg', type=float, default=1.0)
a = ap.parse_args()

raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
vid_id = a.id or slug(a.titulo)
dest_mp4 = os.path.join(raiz, 'videos', vid_id + '.mp4')
dest_jpg = os.path.join(raiz, 'videos', vid_id + '.jpg')
os.makedirs(os.path.dirname(dest_mp4), exist_ok=True)

run(['ffmpeg', '-y', '-loglevel', 'error', '-i', a.arquivo,
     '-vf', "scale='min(720,iw)':-2:flags=lanczos,format=yuv420p",
     '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '24', '-profile:v', 'high',
     '-c:a', 'aac', '-b:a', '128k', '-ac', '2', '-movflags', '+faststart', dest_mp4])
run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', str(a.capa_seg), '-i', dest_mp4,
     '-frames:v', '1', '-vf', "scale='min(540,iw)':-2", '-q:v', '3', dest_jpg])
dur = float(run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                 '-of', 'default=nw=1:nk=1', dest_mp4]).strip() or 0)

lista_path = os.path.join(raiz, 'videos.json')
lista = json.load(open(lista_path, encoding='utf-8')) if os.path.exists(lista_path) else []
lista = [v for v in lista if v.get('id') != vid_id]
item = {'id': vid_id, 'title': a.titulo, 'tag': a.tag, 'date': a.data,
        'src': 'videos/%s.mp4' % vid_id, 'poster': 'videos/%s.jpg' % vid_id,
        'duration': round(dur, 1)}
if a.instagram:
    item['instagram'] = a.instagram
lista.append(item)
lista.sort(key=lambda v: v.get('date', ''), reverse=True)
json.dump(lista, open(lista_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
mb = os.path.getsize(dest_mp4) / 1e6
print('OK: %s (%.1f MB, %.0f s) -> videos.json tem %d vídeo(s)' % (vid_id, mb, dur, len(lista)))
print('Link direto: https://matheusfgarrido.github.io/#v=' + vid_id)
