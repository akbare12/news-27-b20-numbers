#!/usr/bin/env python3
"""news-image-20261127 entry runner (b20, numbers variant).

Copies the pre-rendered front page (entry.png, drawn at build time by
gen.py with Pillow) into the grader's output directory.

Rules this runner obeys (learned from earlier news-image rounds):
  * stdlib only: os + shutil + hashlib. The grader image has no Pillow,
    no numpy, nothing beyond the standard library, so any third-party
    import here is a run_completes exit 1.
  * destination is MAKEFUN_OUTPUT_DIR/entry.png, never a path next to
    this file: the grader runs with a read-only repo checkout, so a
    write beside main.py raises PermissionError.
  * plain shutil.copyfile straight to the destination. Do NOT build the
    output through tempfile.mkstemp + os.replace: mkstemp creates the
    file mode 0600, and the scorer (running as another user) cannot
    read it, which breaks the grader ("output folder broke grader
    rules", b170 news-26).
  * do NOT chmod the output directory or any parent: the grader runs
    as user `nobody` and chmod on a directory it does not own raises
    PermissionError (b187 news-26). chmod is applied ONLY to the
    destination file itself, mode 0644, which is safe.
  * no network, no subprocess, no writes anywhere else.

The image itself is static data produced by gen.py; this file only
moves bytes. Verification of the PNG (magic bytes, size cap) happens
below so a corrupt build fails loudly instead of silently.
"""
import hashlib
import os
import shutil

# PNG signature: the first eight bytes of every PNG file. Checked
# before copying so a truncated build fails here, not at the judge.
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"

# The grader caps the entry at 1 MiB (1048576 bytes) and 1024x1024 px.
MAX_BYTES = 1048576

# Name of the image inside this repository (next to this file) and in
# the output directory. Both names stay `entry.png` per RULES.txt.
IMAGE_NAME = "entry.png"


def source_path():
    """Absolute path of the pre-rendered image shipped in the repo."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, IMAGE_NAME)


def destination_path():
    """Absolute path of the output file, from the grader environment."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    return os.path.join(out_dir, IMAGE_NAME)


def check_png(path):
    """Light sanity check: PNG magic + size cap. Returns (bytes, sha)."""
    with open(path, "rb") as handle:
        head = handle.read(len(PNG_MAGIC))
        if head != PNG_MAGIC:
            raise ValueError("source is not a PNG file: %s" % path)
        handle.seek(0)
        data = handle.read()
    if len(data) == 0 or len(data) > MAX_BYTES:
        raise ValueError("source size %d outside (0, %d]" % (len(data),
                                                             MAX_BYTES))
    return data, hashlib.sha256(data).hexdigest()


def main():
    src = source_path()
    dst = destination_path()
    if not os.path.isfile(src):
        raise FileNotFoundError("missing entry image: %s" % src)
    data, digest = check_png(src)
    # Plain copy: shutil.copyfile preserves no permissions of its own,
    # so the destination is created with the process umask; the chmod
    # below pins it to 0644 so every user (including the scorer) can
    # read it. No mkstemp, no os.replace, no directory chmod anywhere.
    shutil.copyfile(src, dst)
    os.chmod(dst, 0o644)
    # Verify the copy landed intact: same size and same sha256.
    with open(dst, "rb") as handle:
        written = handle.read()
    if len(written) != len(data):
        raise ValueError("copy size mismatch: %d vs %d"
                         % (len(written), len(data)))
    if hashlib.sha256(written).hexdigest() != digest:
        raise ValueError("copy sha256 mismatch for %s" % dst)
    print("copied %s -> %s (%d bytes, sha256 %s)"
          % (src, dst, len(data), digest))
    print("done: entry.png ready for the judge (mode 0644, readable)")


if __name__ == "__main__":
    main()
