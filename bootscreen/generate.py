#!/usr/bin/env python3
from pathlib import Path
from PIL import Image

DESC_PATH = Path("output/desc.txt")
FOLDER_PREFIX = "output/part"
FRAME_FMT = "boot_{:04d}.bmp"
OUT_GIF = Path("boot_animation.gif")
FPS = 30

def main():
    # Parse desc.txt: ignore first column, require start==0, use line index as folder
    ends = []
    for ln, line in enumerate(DESC_PATH.read_text().splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"): 
            continue
        cols = line.split()
        if len(cols) < 3: 
            raise ValueError(f"Bad line {ln}: {line!r}")
        start, end = int(cols[1]), int(cols[2])
        if start != 0 or end < 0:
            raise ValueError(f"Line {ln}: expected '... 0 <end>', got {start} {end}")
        ends.append(end)

    # Collect frame paths in order
    frame_paths = []
    for folder_idx, end in enumerate(ends):
        folder = Path(f"{FOLDER_PREFIX}{folder_idx}")
        if not folder.is_dir():
            raise FileNotFoundError(f"Missing folder: {folder}")
        for i in range(0, end + 1):
            fp = folder / FRAME_FMT.format(i)
            if not fp.exists():
                raise FileNotFoundError(f"Missing frame: {fp}")
            frame_paths.append(fp)

    # Load & normalize images
    images = []
    base_size = None
    for p in frame_paths:
        img = Image.open(p).convert("RGB")
        if base_size is None:
            base_size = img.size
        elif img.size != base_size:
            img = img.resize(base_size, Image.LANCZOS)
        images.append(img)

    if not images:
        raise RuntimeError("No frames found.")
    duration_ms = max(1, int(1000 / FPS))
    images[0].save(
        OUT_GIF,
        save_all=True,
        append_images=images[1:],
        duration=duration_ms,
        loop=0,
        optimize=False,
        disposal=2,
    )
    print(f"Wrote {OUT_GIF}")

if __name__ == "__main__":
    main()
