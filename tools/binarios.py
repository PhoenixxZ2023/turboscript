"""Prepara ou baixa arquivos sem instalá-los nem executá-los."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import tempfile
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
CAT = json.loads((ROOT / "binarios.json").read_text())
FILES = CAT["arquivos"]
URL = "https://github.com/PhoenixxZ2023/turboscript/releases/download/" + CAT["tag"] + "/"


def original(entry):
    blob = subprocess.check_output(["git", "show", CAT["commit"] + ":" + entry["origem"]], cwd=ROOT)
    if entry["membro"]:
        with zipfile.ZipFile(io.BytesIO(blob)) as archive:
            return archive.read(entry["membro"])
    return blob


def verify(name, data):
    entry = FILES[name]
    machine = 62 if name.endswith("-amd64") else 183
    if (data[:6] != b"\x7fELF\x02\x01" or int.from_bytes(data[18:20], "little") != machine
            or len(data) != entry["bytes"] or hashlib.sha256(data).hexdigest() != entry["sha256"]):
        raise ValueError("Arquivo inválido ou adulterado — " + name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("nome", choices=["listar", "preparar", *FILES], default="listar", nargs="?")
    args = parser.parse_args()
    if args.nome == "listar":
        print("\n".join(FILES))
        return
    build = args.nome == "preparar"
    dest = Path("dist" if build else "downloads")
    dest.mkdir(exist_ok=not build, mode=0o700)
    if dest.is_symlink():
        raise ValueError("Diretório inválido")
    for name in FILES if build else [args.nome]:
        if not re.fullmatch(r"[a-zA-Z0-9_-]+-(amd64|arm64)", name):
            raise ValueError(name)
        if build:
            data = original(FILES[name])
        else:
            with urllib.request.urlopen(URL + name, timeout=60) as response:
                if not response.url.startswith("https://"):
                    raise ValueError("HTTPS obrigatório")
                data = response.read(FILES[name]["bytes"] + 1)
        verify(name, data)
        with tempfile.NamedTemporaryFile(dir=dest, delete=False) as tmp:
            tmp.write(data)
        Path(tmp.name).replace(dest / name)
        print("SHA-256 OK", name)
    if build:
        (dest / "SHA256SUMS").write_text("".join(f"{v['sha256']}  {k}\n" for k, v in FILES.items()))


if __name__ == "__main__":
    main()
