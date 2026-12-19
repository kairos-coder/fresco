#!/usr/bin/env python3
"""Pack binary assets as base64 text chunks for GitHub snapshot pushes.

The GitHub connector pushes UTF-8 only (<=2000 files, <=16MiB per snapshot,
no binary) — the house spr-*.js pattern from Gaia. pack.py writes
packs/pack-NN.json {path: base64} chunks under ~2.8MiB each plus a manifest
with sha256 per file; unpack.py side: `pack.py unpack packs/ .` restores
the tree byte-identical. Text files push as themselves, never packed.
"""
import base64, hashlib, json, os, sys

TEXT_EXT = {".md", ".json", ".py", ".html", ".txt", ".ass", ".svg", ".gitignore"}
CHUNK = 2800 * 1024  # connector 413s well under 16MiB; ~2.8MiB chunks proven

def pack(root, outdir):
    os.makedirs(outdir, exist_ok=True)
    manifest, chunk, size, idx = {}, {}, 0, 0
    for dp, dns, fs in os.walk(root):
        dns[:] = [d for d in dns if d not in (".git", ".render-work", "renders-out", "packs")]
        for f in sorted(fs):
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, root)
            if os.path.splitext(f)[1].lower() in TEXT_EXT:
                continue
            data = open(p, "rb").read()
            b64 = base64.b64encode(data).decode()
            manifest[rel] = {"sha256": hashlib.sha256(data).hexdigest(),
                             "bytes": len(data)}
            if size + len(b64) > CHUNK and chunk:
                json.dump(chunk, open(os.path.join(outdir, f"pack-{idx:02d}.json"), "w"))
                idx += 1; chunk, size = {}, 0
            chunk[rel] = b64; size += len(b64)
    if chunk:
        json.dump(chunk, open(os.path.join(outdir, f"pack-{idx:02d}.json"), "w")); idx += 1
    json.dump(manifest, open(os.path.join(outdir, "manifest.json"), "w"), indent=1)
    print(idx, "packs,", len(manifest), "binary files")

def unpack(packdir, root):
    manifest = json.load(open(os.path.join(packdir, "manifest.json")))
    done = 0
    for f in sorted(os.listdir(packdir)):
        if not (f.startswith("pack-") and f.endswith(".json")):
            continue
        for rel, b64 in json.load(open(os.path.join(packdir, f))).items():
            data = base64.b64decode(b64)
            assert hashlib.sha256(data).hexdigest() == manifest[rel]["sha256"], rel
            dst = os.path.join(root, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            open(dst, "wb").write(data); done += 1
    print(done, "files restored, sha256 verified")

if __name__ == "__main__":
    if sys.argv[1] == "pack":
        pack(sys.argv[2], sys.argv[3])
    else:
        unpack(sys.argv[2], sys.argv[3])
