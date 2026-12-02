# Publicar vídeos na seção CONTEÚDOS

A aba **CONTEÚDOS** do site lê `videos.json`. Ela fica escondida enquanto a lista estiver vazia.

Para cada vídeo novo (o mesmo MP4 postado no Instagram):

```bash
python3 ferramentas/publicar_video.py caminho/do/video.mp4 \
  --titulo "Por que fibras tortas fazem mais força" \
  --tag "Biomecânica" \
  --instagram "https://www.instagram.com/reel/XXXX/"
git add videos videos.json && git commit -m "Vídeo: <título>" && git push
```

- O script converte para 720p leve (cerca de 4 a 8 MB por minuto), gera a capa e põe o vídeo no topo da lista (mais recente primeiro).
- `--tag` define a aba do vídeo no site. Use **exatamente** um destes quatro assuntos: `Fisiologia`, `Biomecânica`, `Bioquímica` ou `Teoria e Prática` (treino aplicado, métodos como cluster set, execução). Se ficar vazio ou for outro nome, o site coloca em "Teoria e Prática".
- `--instagram` mostra o botão "Ver no Instagram".
- Cada vídeo tem link direto: `https://matheusfgarrido.github.io/#v=<id>`.
- Para remover um vídeo: apague a entrada em `videos.json` e os arquivos `videos/<id>.mp4` e `.jpg`.
