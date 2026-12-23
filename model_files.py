"""Cache the licensed model separately from the GUI."""

import hashlib
from pathlib import Path
from huggingface_hub import snapshot_download

REPO = "neuphonic/neutts-mini-1"
REVISION = "0d00c58515ae2063ef41a9781a64005a0bab6ed0"


def model_path(download=False):
    return Path(
        snapshot_download(
            REPO,
            revision=REVISION,
            local_files_only=not download,
            allow_patterns=[
                "*.gguf",
                "*.mlmodelc/*",
                "japanese/*",
                "config.json",
                "SHA256SUMS",
                "LICENSE",
            ],
        )
    )


if __name__ == "__main__":
    from huggingface_hub import get_token, login
    from huggingface_hub.errors import GatedRepoError

    print(f"First accept the model terms at https://huggingface.co/{REPO}")
    if not get_token():
        print("Use a Hugging Face read token with access to the model.")
        login(add_to_git_credential=False)
    try:
        root = model_path(download=True)
    except GatedRepoError:
        raise SystemExit(
            "Model access denied. Check the terms and token permissions in the README."
        )
    for line in (root / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split(maxsplit=1)
        with (root / name).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise SystemExit(f"Checksum failed for {name}")
    print("Model verified. Run ./start.sh to open the GUI.")
