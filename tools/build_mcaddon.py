# -*- coding: utf-8 -*-
"""
生成 → 検査 → BP と RP を 1 つの .mcaddon にまとめる。

    python tools/build_mcaddon.py

出力: dist/building_blocks_plus.mcaddon
あわせて Minecraft の com.mojang にも直接入れる（deploy()）。
"""

import json
import os
import shutil
import subprocess
import zipfile

import check
import generate

ROOT = generate.ROOT
OUT = os.path.join(ROOT, "dist", "building_blocks_plus.mcaddon")
MOJANG = os.path.join(os.environ.get("APPDATA", ""), "Minecraft Bedrock", "Users", "Shared", "games", "com.mojang")


def pack_uuid(folder):
    try:
        with open(os.path.join(folder, "manifest.json"), encoding="utf-8-sig") as f:
            return json.load(f)["header"]["uuid"]
    except (OSError, ValueError, KeyError):
        return None


def deploy():
    """BP/RP を com.mojang の behavior_packs / resource_packs に丸ごと置き換えで入れる。
    入れ先はフォルダ名でなく manifest の UUID で探す（.mcaddon を取り込むと pack(3) のような名前になるため）。"""
    if not os.path.isdir(MOJANG):
        print("deploy: com.mojang が無いので飛ばす", MOJANG)
        return
    out = subprocess.run(["tasklist"], capture_output=True, text=True, errors="ignore").stdout.lower()
    if "minecraft" in out:
        print("deploy: Minecraft が起動中なので飛ばす（終了してから python tools/build_mcaddon.py をもう一度）")
        return
    for src, sub in ((generate.BP, "behavior_packs"), (generate.RP, "resource_packs")):
        parent = os.path.join(MOJANG, sub)
        uuid = pack_uuid(src)
        dsts = [os.path.join(parent, d) for d in os.listdir(parent) if pack_uuid(os.path.join(parent, d)) == uuid]
        for dst in dsts or [os.path.join(parent, os.path.basename(src))]:
            shutil.rmtree(dst, ignore_errors=True)
            shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__"))
            print("deploy ->", dst)


def main():
    generate.main()
    check.main()
    for test in ("test_rotate.mjs", "test_reshape.mjs"):
        subprocess.run(["node", os.path.join(ROOT, "tools", test)], check=True)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    count = 0
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as zf:
        for base in (generate.BP, generate.RP):
            pack = os.path.basename(base)
            for dirpath, dirnames, filenames in os.walk(base):
                dirnames[:] = [d for d in dirnames if d != "__pycache__"]
                for name in filenames:
                    full = os.path.join(dirpath, name)
                    zf.write(full, (pack + "/" + os.path.relpath(full, base)).replace("\\", "/"))
                    count += 1
    print("built %s (%d files, %.1f KB)" % (OUT, count, os.path.getsize(OUT) / 1024))
    deploy()


if __name__ == "__main__":
    main()
