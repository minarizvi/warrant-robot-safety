"""Optional high-resolution rendering. Requires Playwright, Chromium and FFmpeg."""
import os
import subprocess
from tempfile import TemporaryDirectory
from pathlib import Path

from playwright.sync_api import sync_playwright

from .placement import ROOT, frame, load


def main():
    runs = load()
    out = ROOT / 'docs/media'
    out.mkdir(exist_ok=True)
    with TemporaryDirectory() as tmp, sync_playwright() as api:
        browser = api.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        page = browser.new_page(viewport={'width': 840, 'height': 422}, device_scale_factor=2)
        steps = sorted(set(range(0, 300, 3)) | {55, 92, 163, 299})
        for i, step in enumerate(steps):
            svg = frame(runs, step)
            page.set_content('<body style="margin:0">' + ''.join(svg.parts) + '</svg></body>')
            page.screenshot(path=Path(tmp) / f'{i:03}.png')
        browser.close()
        ffmpeg = [os.getenv('FFMPEG', 'ffmpeg'), '-loglevel', 'error', '-y', '-framerate', '15',
                  '-i', str(Path(tmp) / '%03d.png'), '-map_metadata', '-1', '-an']
        subprocess.run(ffmpeg + ['-vf', 'tpad=stop_mode=clone:stop_duration=2', '-c:v', 'libx264',
                                '-crf', '16', '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
                                str(out / 'placement.mp4')], check=True)
        palette = ('scale=840:422:flags=lanczos,split[a][b];[a]palettegen=max_colors=128[p];'
                   '[b][p]paletteuse=dither=none')
        subprocess.run(ffmpeg + ['-filter_complex', palette, '-final_delay', '200',
                                str(out / 'placement.gif')], check=True)


if __name__ == '__main__':
    main()
