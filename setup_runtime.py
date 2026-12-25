"""Prepare a Windows x64 source checkout with Python 3.12."""
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import venv

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "runtime"
MODEL = "https://www.modelscope.cn/models/iic/speech_paraformer-large_asr_nat-zh-cn-16k-common-vocab8404-onnx/resolve/7162433de474912574f9d03122263776db5b046a/"
FILES = {
    "model_quant.onnx": ("para.onnx", "c3a06538f867c8e3d9bb9c9e1b44b126a50d732862f6c428b1b5896ee9be65c5"),
    "am.mvn": ("am.mvn", "29b3c740a2c0cfc6b308126d31d7f265fa2be74f3bb095cd2f143ea970896ae5"),
    "tokens.json": ("tokens.json", "2b20c2b12572d682afff84ce1c8d560f67b8b32a4c1f21567411d141ed352127"),
}


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main():
    if os.name != "nt" or sys.version_info[:2] != (3, 12) or sys.maxsize <= 2**32:
        raise SystemExit("Use Windows x64 with Python 3.12.")
    (ROOT / "notes").mkdir(exist_ok=True)
    DATA.mkdir(exist_ok=True)
    if not (DATA / "python/python.exe").exists():
        env = DATA / "venv"
        venv.create(env, with_pip=True)
        python = env / "Scripts/python.exe"
        subprocess.run([python, "-m", "pip", "install", "numpy==2.3.5", "onnxruntime==1.32.0",
                        "kaldi-native-fbank==1.24.0", "imageio-ffmpeg==0.8.2"], check=True)
        ffmpeg = next((env / "Lib/site-packages/imageio_ffmpeg/binaries").glob("ffmpeg*.exe"))
        shutil.copyfile(ffmpeg, DATA / "ffmpeg.exe")
    for source, (name, expected) in FILES.items():
        path = DATA / name
        if path.exists() and digest(path) == expected:
            continue
        temp = path.with_suffix(".part")
        subprocess.run(["curl.exe", "-fL", "--retry", "3", "-o", temp, MODEL + source], check=True)
        if digest(temp) != expected:
            raise ValueError(f"Checksum failed for {source}")
        temp.replace(path)
    print("Ready.")


if __name__ == "__main__":
    main()
