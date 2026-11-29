import os
import re
import subprocess
import tempfile
from pathlib import Path

os.environ["OPENCV_IO_ENABLE_OPENEXR"] = "1"
import cv2
import numpy as np

HDRMERGE = Path(r"C:\Program Files\Hugin\bin\hugin_hdrmerge.exe")


def _parse_exposure(txt_path):
    """Read 'ExposureTime: 1/32' (or '0.03125') and return seconds."""
    m = re.search(r"ExposureTime:\s*([\d.]+)(?:/([\d.]+))?",
                  Path(txt_path).read_text())
    if not m:
        raise ValueError(f"No ExposureTime found in {txt_path}")
    return float(m.group(1)) / (float(m.group(2)) if m.group(2) else 1.0)


def _exposure_files(images, folder):
    """Match each image to a .txt: same stem first, else sorted order."""
    same = [p.with_suffix(".txt") for p in images]
    if all(p.exists() for p in same):
        return same
    txts = sorted(folder.glob("*.txt"), key=lambda p: (len(p.stem), p.stem))
    if len(txts) != len(images):
        raise ValueError(
            f"Found {len(txts)} exposure .txt files for {len(images)} images in {folder}"
        )
    return txts


def run_khan(input_folder, output_path, iterations=4, sigma=30):
    input_folder = Path(input_folder)
    output_path = Path(output_path)

    images = sorted(
        input_folder.glob("*.tiff"),
        key=lambda p: int(p.stem)
    )

    if len(images) < 2:
        raise ValueError(
            f"Expected at least 2 TIFF images in {input_folder}, "
            f"found {len(images)}."
        )

    if not HDRMERGE.exists():
        raise FileNotFoundError(f"Hugin executable not found: {HDRMERGE}")

    output_path.parent.mkdir(parents=True, exist_ok=True)

    exposure_files = _exposure_files(images, input_folder)

    with tempfile.TemporaryDirectory() as tmp:
        # hugin_hdrmerge does not read exposure data, so convert every image
        # to linear radiance (value / max / exposure time) first.
        linear = []
        for image, txt in zip(images, exposure_files):
            raw = cv2.imread(str(image), cv2.IMREAD_UNCHANGED)
            if raw is None:
                raise ValueError(f"Could not read {image}")
            data = raw.astype(np.float32) / float(np.iinfo(raw.dtype).max)
            data = data ** 2.2 
            data /= _parse_exposure(txt)
            out = Path(tmp) / f"{image.stem}.tif"
            cv2.imwrite(str(out), data)  # 32-bit float TIFF
            linear.append(out)

        command = [
            str(HDRMERGE),
            "-m", "khan",
            "-i", str(iterations),
            "-s", str(sigma),
            "-v",
            "-o", str(output_path),
            *[str(p) for p in linear]
        ]

        print(f"Running Khan on {len(images)} images:")
        for image, txt in zip(images, exposure_files):
            print(f"  {image.name}  (exposure {_parse_exposure(txt):.6g}s)")

        subprocess.run(command, check=True)

    print(f"\nHDR image saved to: {output_path}")


if __name__ == "__main__":
    run_khan(
        input_folder="inputs/16",
        output_path="outputs/16_khan.exr"
    )