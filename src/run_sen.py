"""Run Sen et al. 2012 (patch-based HDR reconstruction) MATLAB code from Python.

Code: https://web.ece.ucsb.edu/~psen/hdrvideo (non-commercial research use only).
Download and unzip it into ./sen_code (or pass code_dir).

The MATLAB entry point is NOT known to this wrapper, so you must provide the
call template once, via the SEN_MATLAB_CALL constant below, the SEN_MATLAB_CALL
environment variable, or the `call` argument. Placeholders:
    {input}       absolute path of the exposure folder
    {output}      absolute path of a temporary .hdr file MATLAB must write
    {code}        absolute path of the Sen source folder
    {reference}   reference exposure index (run_sen's `reference` argument)
    {iterations}  number of iterations (run_sen's `iterations` argument)
Example:  "main('{input}', '{output}', {reference})"
"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SEN_CODE_DIR = Path("sen_code")
SEN_MATLAB_CALL = (
    "global refImgNum; path(path,'MexFiles'); path(path,'Functions'); "
    "InitParams('{profile}'); refImgNum = [{reference}]; "
    "[inputLDRs, exposureTimes, numImages] = ReadSceneFiles('{scenes}', '{scene}', 'Results', '{profile}'); "
    "[alignedVotedImages, alignedImages, HDR] = GenerateHDR(inputLDRs, exposureTimes, '{scene}'); "
    "hdrwrite(HDR, '{output}');"
)

IMG_EXTS = {".tif", ".tiff", ".png", ".jpg", ".jpeg"}
RESULT_EXTS = {".hdr", ".exr", ".pfm"}


def _mq(p):
    return str(p).replace("'", "''")


def _find_runtime():
    m = shutil.which("matlab")
    if m:
        return m
    sys.exit("[error] 'matlab' not found on PATH.")


def _snapshot(root):
    snap = {}
    for p in Path(root).rglob("*"):
        if p.is_file():
            st = p.stat()
            snap[p] = (st.st_mtime, st.st_size)
    return snap


def _to_exr(src: Path, dst: Path):
    if src.suffix.lower() == ".exr":
        shutil.copy2(src, dst)
        return dst

    if src.suffix.lower() == ".hdr":
        import cv2
        import OpenEXR
        import Imath
        import numpy as np

        img = cv2.imread(
            str(src),
            cv2.IMREAD_UNCHANGED | cv2.IMREAD_ANYDEPTH
        )

        if img is None:
            raise RuntimeError(f"Could not read MATLAB result {src}")

        # Save as 32-bit float EXR
        h, w = img.shape[:2]
        header = OpenEXR.Header(w, h)
        header["channels"] = {
            "B": Imath.Channel(Imath.PixelType(Imath.PixelType.FLOAT)),
            "G": Imath.Channel(Imath.PixelType(Imath.PixelType.FLOAT)),
            "R": Imath.Channel(Imath.PixelType(Imath.PixelType.FLOAT))
        }

        exr = OpenEXR.OutputFile(str(dst), header)

        try:
            exr.writePixels({
                "B": img[:, :, 0].astype(np.float32).tobytes(),
                "G": img[:, :, 1].astype(np.float32).tobytes(),
                "R": img[:, :, 2].astype(np.float32).tobytes()
            })
        finally:
            exr.close()

        return dst


def run_sen(input_folder, output_path, iterations=None, reference=None,
            code_dir=None, call=None, timeout=None, profile="normal"):
    input_folder = Path(input_folder).resolve()
    output_path = Path(output_path).resolve()
    code_dir = Path(code_dir or SEN_CODE_DIR).resolve()
    call = call or os.environ.get("SEN_MATLAB_CALL") or SEN_MATLAB_CALL

    if not input_folder.is_dir():
        raise FileNotFoundError(f"Input folder not found: {input_folder}")
    if not any(p.suffix.lower() in IMG_EXTS for p in input_folder.iterdir()):
        raise FileNotFoundError(f"No exposure images in {input_folder}")
    if not code_dir.is_dir():
        raise FileNotFoundError(f"Sen MATLAB code not found at {code_dir}")
    if not call:
        raise RuntimeError(
            "No MATLAB call configured. Set SEN_MATLAB_CALL in src/run_sen.py, "
            "the SEN_MATLAB_CALL env var, or pass --call. Look at the .m files "
            "in the Sen code to find the entry point.")

    values = {"{input}": _mq(input_folder), "{code}": _mq(code_dir),
              "{scenes}": _mq(input_folder.parent), "{scene}": _mq(input_folder.name),
              "{profile}": profile,
              "{reference}": "" if reference is None else reference,
              "{iterations}": iterations}
    for key, val in values.items():
        if key in call:
            if val is None:
                raise ValueError(f"--call uses {key} but no value was given")
            call = call.replace(key, str(val))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    before = _snapshot(code_dir)

    with tempfile.TemporaryDirectory() as tmp:
        tmp_hdr = Path(tmp) / "sen_result.hdr"
        call = call.replace("{output}", _mq(tmp_hdr))
        c = _mq(code_dir)
        script = (f"addpath(genpath('{c}')); cd('{c}'); "
                  f"try, {call}; catch ME, disp(getReport(ME)); exit(1); end; "
                  f"exit(0);")
        cmd = [_find_runtime(), "-batch", script]
        print(f"[sen] running MATLAB: {call}")
        proc = subprocess.run(cmd, timeout=timeout)
        if proc.returncode != 0:
            raise RuntimeError(f"MATLAB exited with code {proc.returncode}")

        result = tmp_hdr if tmp_hdr.exists() else None
        if result is None:  # code wrote somewhere else: pick newest new file
            after = _snapshot(code_dir)
            new = [p for p, m in after.items()
                   if p.suffix.lower() in RESULT_EXTS and before.get(p) != m]
            if new:
                result = max(new, key=lambda p: p.stat().st_mtime)
                print(f"[sen] using result written by MATLAB: {result}")
        if result is None:
            raise RuntimeError(
                "MATLAB finished but no .hdr/.exr/.pfm result was found. Make "
                "the call write to {output}.")
        final = _to_exr(result, output_path)

    print(f"[sen] saved {final}")
    return final