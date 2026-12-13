"""Rebuild the local Windows lab from pinned downloads. Uses the project's PyTorch."""
import hashlib
import subprocess
import sys
import zipfile
from pathlib import Path

root = Path(__file__).resolve().parent / ".venv"
py = root / "Scripts/python.exe"
if not py.exists():
    subprocess.run([sys.executable, "-m", "venv", "--system-site-packages", str(root)], check=True)
subprocess.run([py, "-c", "import torch"], check=True)
subprocess.run([py, "-m", "pip", "install", "transformers==4.53.3",
                "huggingface-hub==0.36.2", "tokenizers==0.21.4"], check=True)


def download(url, name, sha):
    dest = root / name
    dest.parent.mkdir(parents=True, exist_ok=True)
    def valid(path):
        if not path.exists():
            return False
        with path.open("rb") as f:
            return hashlib.file_digest(f, "sha256").hexdigest() == sha.lower()
    if not valid(dest):
        tmp = dest.with_name(dest.name + ".part")
        subprocess.run(["curl.exe", "-fL", "--retry", "3", "-o", tmp, url], check=True)
        if not valid(tmp):
            raise RuntimeError(f"Checksum failed for {name}")
        tmp.replace(dest)
    print("Verified", name)
    return dest


smol = "https://huggingface.co/HuggingFaceTB/SmolLM2-135M/resolve/93efa2f097d58c2a74874c7e644dbc9b0cee75a2/"
for name, sha in {
    "config.json": "1D556EAB73B69C7F11F64C557A2F9C6F440BD4C6B89BB2584A6B498C92603843",
    "generation_config.json": "2056C988E990B0D13670F63F2F3B87B3B6D07EDAF7A3416998BA27DAB2D8A059",
    "model.safetensors": "80521B40281D6CE74E35C9282C22539E75AA0AC8578892B2A59955EF78D55DA1",
    "special_tokens_map.json": "E786B595B9A23148BF1630DF78D9037A048EA671E48BFD3549A1E3C233742BB3",
    "tokenizer_config.json": "4BB9AF56A342753D39374F4016A16574CAB299FE088E896F425CE3C433F61424",
    "tokenizer.json": "9CA9ACDDB6525A194EC8AC7A87F24FBBA7232A9A15FFA1AF0C1224FCD888E47C"
}.items():
    download(smol + name, "models/smol/" + name, sha)
download("https://huggingface.co/Qwen/Qwen3-1.7B-GGUF/resolve/90862c4b9d2787eaed51d12237eafdfe7c5f6077/Qwen3-1.7B-Q8_0.gguf",
         "models/qwen.gguf", "061b54daade076b5d3362dac252678d17da8c68f07560be70818cace6590cb1a")
archive = download("https://github.com/ggml-org/llama.cpp/releases/download/b13171/llama-b13171-bin-win-cpu-x64.zip",
                   "llama.zip", "5d91f747a77f5418ba825ec7f6b7a51c31fdbada720a51ad6ba3c3982525fbef")
with zipfile.ZipFile(archive) as z:
    z.extractall(root / "llama")
