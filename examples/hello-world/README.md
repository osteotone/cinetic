# Hello World

[Download the 10-second MP4](https://raw.githubusercontent.com/osteotone/cinetic/media/hello-world.mp4) · 1920 × 1080 · 60 fps · stereo

A paper plane flies over the greeting. The **o** opens into a spinning globe, and the plane loops under the complete title. The quiet beats let you read each word. The last 1.1 seconds hold the finished design.

## Make another film in Codex

Open this checkout in Codex and describe what you want. For example, try either prompt.

> Use $cinetic-studio to render the paper-plane greeting with “Good Morning” and give me the MP4.

> Use $cinetic-studio to make a new 15-second vertical video about sunrise in Cairo. Use warm colors, animated lettering and a gentle instrumental score. Deliver the MP4 and editable source.

Codex can change the scene, timing, sound and aspect ratio. The sample renderer alone takes one or two words of up to 24 characters in total. Short Latin words work best with the supplied layout.

## Repeat the greeting from GitHub

Once the [manual workflow](../../.github/workflows/render-greeting.yml) is on your default branch and GitHub Actions is enabled, open **Actions → Render a greeting → Run workflow**. Enter the words and start the run. When it finishes, download **greeting.mp4** under **Artifacts**. The workflow installs the dependencies on a fresh runner and checks the resulting movie. Inputs and artifacts on public repositories can be public.

## Render locally

From the root of a Linux checkout with symlink support, use Python 3.12 and FFmpeg with ffprobe and libx264. On Ubuntu, install any missing system packages first.

```sh
sudo apt-get update
sudo apt-get install -y ffmpeg fonts-dejavu-core libgl1 libegl1 libfontconfig1 python3-venv
```

```sh
bash scripts/setup-studio.sh
.venv/bin/python examples/hello-world/render.py
.venv/bin/python skills/cinetic-studio/scripts/review.py out/hello-world.mp4 \
  --fps 60 --size 1920x1080 --seconds 10 --web --strict-cadence --max-peak -1 --out out/review
```

The setup script installs the Studio dependencies in `.venv` and checks imports. Set `PYTHON=python3.12` when running setup to choose that interpreter. For a quick 640 × 360 proof with a new title, choose a fresh output name.

```sh
.venv/bin/python examples/hello-world/render.py --preview --text "Good Morning" --output out/morning.mp4
```

Use `--font /path/to/font.ttf` to choose a different local sans serif. Edit [art.py](art.py) for the artwork and movement, [score.py](score.py) for the original five-bar instrumental and flight sounds, and [render.py](render.py) for the export. After setup, the render works offline.

## Credits

The globe uses a raster mask of [Natural Earth 1:110m land polygons](https://www.naturalearthdata.com/downloads/110m-physical-vectors/110m-land/) ([public domain](https://www.naturalearthdata.com/about/terms-of-use/)). The mask maps longitude and latitude onto a 4096 × 2048 canvas. DejaVu Sans Bold supplies the outlines. Cinetic Studio shapes the text, renders the frames and masters the audio. The animation and synthesized soundtrack use no stock footage or recorded music.
