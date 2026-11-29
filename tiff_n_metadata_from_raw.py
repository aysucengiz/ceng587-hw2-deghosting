
import subprocess
import argparse
import logging
from pathlib import Path

RAW_EXTENSIONS = {
    ".dng", ".cr2", ".cr3", ".nef",
    ".arw", ".orf", ".rw2", ".raf"
}

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S"
)

logger = logging.getLogger(__name__)


def process_images(raw_folder, tiff_folder, metadata_folder,
                   rawtherapee, exiftool):

    logger.info("Starting RAW processing...")
    logger.info(f"RAW folder: {raw_folder}")
    logger.info(f"TIFF output: {tiff_folder}")
    logger.info(f"Metadata output: {metadata_folder}")

    # Check input and executables
    if not raw_folder.is_dir():
        logger.error(f"RAW folder does not exist: {raw_folder}")
        return

    if not rawtherapee.is_file():
        logger.error(f"RawTherapee not found: {rawtherapee}")
        return

    if not exiftool.is_file():
        logger.error(f"ExifTool not found: {exiftool}")
        return

    # Create output folders
    tiff_folder.mkdir(parents=True, exist_ok=True)
    metadata_folder.mkdir(parents=True, exist_ok=True)

    images = [
        p for p in raw_folder.iterdir()
        if p.is_file() and p.suffix.lower() in RAW_EXTENSIONS
    ]

    total = len(images)

    logger.info(f"Found {total} RAW images.")

    if total == 0:
        logger.warning("No RAW images found.")
        return

    success = 0
    failed = 0

    for index, image_path in enumerate(images, start=1):

        name = image_path.stem

        logger.info(f"[{index}/{total}] Processing {image_path.name}")

        # 1. Extract EXIF metadata
        logger.info("Extracting EXIF metadata...")

        try:
            result = subprocess.run(
                [
                    str(exiftool),
                    "-fast",
                    "-s3",
                    "-ExposureTime",
                    "-ISO",
                    "-FNumber",
                    str(image_path)
                ],
                capture_output=True,
                text=True,
                timeout=15
            )

            values = result.stdout.strip().splitlines()

            if len(values) != 3 or any(not v.strip() for v in values):
                logger.error(f"Missing EXIF metadata: {image_path.name}")
                failed += 1
                continue

            exposure, iso, aperture = values

            logger.info(
                f"Exposure: {exposure} | ISO: {iso} | "
                f"Aperture: {aperture}"
            )

        except (subprocess.CalledProcessError, OSError) as e:
            logger.error(f"EXIF extraction failed: {e}")
            failed += 1
            continue

        # 2. Save metadata TXT
        logger.info("Saving metadata TXT...")

        txt_path = metadata_folder / f"{name}.txt"

        try:
            with open(txt_path, "w", encoding="utf-8") as file:
                file.write(f"ExposureTime: {exposure}\n")
                file.write(f"ISO: {iso}\n")
                file.write(f"FNumber: {aperture}\n")

            logger.info(f"Metadata saved: {txt_path}")

        except OSError as e:
            logger.error(f"Could not save metadata: {e}")
            failed += 1
            continue

        # 3. Convert RAW to 16-bit TIFF
        # 3. Convert RAW to 16-bit TIFF
        logger.info("Converting RAW to 16-bit TIFF...")

        try:
            command = [
                str(rawtherapee),
                "-o", str(tiff_folder),
                "-t",
                "-b16",
                "-Y",
                str(image_path)
            ]

            logger.info(f"Command: {' '.join(command)}")

            conversion = subprocess.run(
                [
                    str(rawtherapee),
                    "-o", str(tiff_folder),
                    "-t",
                    "-b16",
                    "-Y",
                    "-c",
                    str(image_path)
                ],
                capture_output=True,
                text=True
            )
            logger.info(f"RawTherapee return code: {conversion.returncode}")

            if conversion.stdout.strip():
                logger.info(f"RawTherapee output:\n{conversion.stdout.strip()}")

            if conversion.stderr.strip():
                logger.error(f"RawTherapee error:\n{conversion.stderr.strip()}")
            
            tiff_path = tiff_folder / f"{name}.tif"

            if conversion.returncode != 0:
                logger.error(f"Conversion failed: {image_path.name}")
                failed += 1
                continue

            if not tiff_path.exists():
                logger.error(f"TIFF not found at expected path: {tiff_path}")
                logger.info(f"Files currently in output folder: {list(tiff_folder.iterdir())}")
                failed += 1
                continue

            logger.info(f"TIFF saved: {tiff_path}")
            
            generated_path = tiff_folder / f"{image_path.stem}.tif"
            output_path = tiff_folder / f"{image_path.stem}.tiff"

            if generated_path.exists():
                generated_path.rename(output_path)
            success += 1

        except subprocess.TimeoutExpired:
            logger.error(f"RawTherapee timed out: {image_path.name}")
            failed += 1

        except OSError as e:
            logger.error(f"Could not execute RawTherapee: {e}")
            failed += 1
            
    # Rename TIFF files
    tiff_files = list(tiff_folder.glob("*EXP*.tiff"))

    for tiff_path in tiff_files:
        exposure_number = int(tiff_path.stem.split("EXP")[-1])
        new_path = tiff_folder / f"{exposure_number + 1}.tiff"

        if new_path.exists():
            new_path.unlink()

        tiff_path.replace(new_path)
        logging.info(f"Renamed {tiff_path.name} -> {new_path.name}")


    # Rename metadata files
    txt_files = list(metadata_folder.glob("*EXP*.txt"))

    for txt_path in txt_files:
        exposure_number = int(txt_path.stem.split("EXP")[-1])
        new_path = metadata_folder / f"{exposure_number + 1}.txt"

        if new_path.exists():
            new_path.unlink()

        txt_path.replace(new_path)
        logging.info(f"Renamed {txt_path.name} -> {new_path.name}")
        
    logger.info("=" * 45)
    logger.info("PROCESSING FINISHED")
    logger.info(f"Total images: {total}")
    logger.info(f"Successful: {success}")
    logger.info(f"Failed: {failed}")
    logger.info("=" * 45)


if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="Extract RAW metadata and convert RAW images to TIFF."
    )

    parser.add_argument(
        "--raw",
        type=Path,
        required=True,
        help="Folder containing RAW images"
    )

    parser.add_argument(
        "--tiff",
        type=Path,
        required=True,
        help="Output folder for TIFF images"
    )

    parser.add_argument(
        "--metadata",
        type=Path,
        required=True,
        help="Output folder for metadata TXT files"
    )

    parser.add_argument(
        "--rawtherapee",
        type=Path,
        required=True,
        help="Path to RawTherapee CLI executable"
    )

    parser.add_argument(
        "--exiftool",
        type=Path,
        required=True,
        help="Path to ExifTool executable"
    )

    args = parser.parse_args()

    process_images(
        args.raw,
        args.tiff,
        args.metadata,
        args.rawtherapee,
        args.exiftool
    )
