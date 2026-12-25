"""合併 UMA 權重、核對 SHA-256，並放進 fairchem 的快取，讓 fairchem 不必連線下載。

權重分放在 UMA-checkpoint-part1、part2、part3 三個 repo。先把三個都下載到同一個資料夾，
再執行 part1 裡的這支程式，它會自動到旁邊的資料夾找齊分塊。

用法（在要跑 tsfinder 的 Linux / WSL 裡）：
    python3 install.py                 # 放到 ~/.cache/fairchem（或 $FAIRCHEM_CACHE_DIR）
    python3 install.py --cache 資料夾   # 放到別的快取資料夾
已經存在的檔案不會被覆蓋。
"""
import argparse
import hashlib
import os
import sys
from pathlib import Path

REVISION = "8ef2cf78aad94956227a2dc7d59051a73b4a35ce"
N_PARTS = 14
REPO = "UMA-checkpoint-part"
REPO_PARTS = {1: range(0, 5), 2: range(5, 10), 3: range(10, 14)}   # 各 repo 放哪幾塊
FILES = {
    "checkpoints/uma-s-1p1.pt": (
        [f"parts/uma-s-1p1.pt.part{i:02d}" for i in range(N_PARTS)],
        "07068e9c76702ca173d13155095f2117c1b327ec228557e64cd2709c777b824a"),
    "references/iso_atom_elem_refs.yaml": (
        ["references/iso_atom_elem_refs.yaml"],
        "8d6b57a33c6a139f80cd706f253a030bd9d93cbfb1bbe33fba066e23b7e8c29e"),
    "references/form_elem_refs.yaml": (
        ["references/form_elem_refs.yaml"],
        "6de4f5105106bbb31fdc04b3fa215c50d379f043f3b6527e287475a3c2255c75"),
}


def subdirs(base):
    try:
        return sorted(d for d in base.iterdir()
                      if d.name.lower().startswith(REPO.lower()) and d.is_dir())
    except OSError:   # 沒有權限列出的資料夾就略過
        return []


def search_dirs(here):
    """自己的資料夾，加上旁邊的 UMA-checkpoint-part*；ZIP 解壓後多一層同名資料夾也找得到。"""
    dirs = [here]
    for base in (here.parent, here.parent.parent):
        for d in subdirs(base):
            dirs += [d] + subdirs(d)
    return dirs


def locate(name, dirs):
    return next((d / name for d in dirs if (d / name).is_file()), None)


def repo_of(name):
    """分塊放在哪個 repo；其他檔案都在 part1。"""
    tail = name.rsplit(".part", 1)[-1]
    if tail.isdigit():
        return next(REPO + str(n) for n, r in REPO_PARTS.items() if int(tail) in r)
    return REPO + "1"


def chunks(paths):
    for path in paths:
        with open(path, "rb") as f:
            while True:
                block = f.read(1 << 20)
                if not block:
                    break
                yield block


def sha256(path):
    h = hashlib.sha256()
    for block in chunks([path]):
        h.update(block)
    return h.hexdigest()


def main():
    here = Path(__file__).resolve().parent
    default = os.environ.get("FAIRCHEM_CACHE_DIR") or Path.home() / ".cache" / "fairchem"
    ap = argparse.ArgumentParser(description="安裝 UMA 模型到 fairchem 快取")
    ap.add_argument("--cache", type=Path, default=Path(default))
    root = ap.parse_args().cache.expanduser() / "models--facebook--UMA"

    dirs = search_dirs(here)
    found = {p: locate(p, dirs) for parts, _ in FILES.values() for p in parts}
    missing = [p for p, path in found.items() if path is None]
    if missing:
        repos = sorted({repo_of(p) for p in missing})
        sys.exit("缺少檔案：" + "、".join(missing) + "。\n請下載 " + "、".join(repos)
                 + "，和這個資料夾放在同一層，再執行一次。")

    for name, (parts, digest) in FILES.items():
        target = root / "snapshots" / REVISION / name
        if target.exists():
            if sha256(target) != digest:
                sys.exit(f"已有內容不同的檔案，沒有覆蓋：{target}")
            print(f"已存在：{target}")
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        tmp = target.with_name(target.name + ".tmp")
        h = hashlib.sha256()
        try:
            with open(tmp, "wb") as out:
                for block in chunks([found[p] for p in parts]):
                    out.write(block)
                    h.update(block)
            if h.hexdigest() != digest:
                sys.exit(f"校驗不符，沒有安裝：{name}。請在三個資料夾各執行 "
                         "sha256sum -c SHA256SUMS，重新下載有問題的那個 repo。")
            os.replace(tmp, target)
        finally:
            if tmp.exists():
                tmp.unlink()
        print(f"已安裝：{target}")
    ref = root / "refs" / "main"
    if not ref.exists():
        ref.parent.mkdir(parents=True, exist_ok=True)
        ref.write_text(REVISION)
    print("完成，SHA-256 相符。")


if __name__ == "__main__":
    main()
