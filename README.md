# UMA 模型權重（uma-s-1p1）第 1 部分，共 3 部分

UMA 是 Meta FAIR Chemistry 的通用原子模型，可以快速計算分子的能量和受力。[tsfinder](https://github.com/chihyu-wang-tsmc/tsfinder) 的行程二（`search`）可以用它篩選過渡態候選，指令是 `--surface uma`。

權重有 1.17 GB，所以切成 14 塊，分放在三個 repo，每個 repo 都在 550 MiB 以內。內容沒有修改。**三個都要下載才能安裝。**

| Repo | 內容 | 大小 |
|---|---|---|
| [UMA-checkpoint-part1](https://github.com/chihyu-wang-tsmc/UMA-checkpoint-part1)（這裡） | 分塊 00–04、安裝腳本、元素參考能量 | 429 MiB |
| [UMA-checkpoint-part2](https://github.com/chihyu-wang-tsmc/UMA-checkpoint-part2) | 分塊 05–09 | 429 MiB |
| [UMA-checkpoint-part3](https://github.com/chihyu-wang-tsmc/UMA-checkpoint-part3) | 分塊 10–13 | 261 MiB |

這個 repo 的檔案：

| 檔案 | 用途 |
|---|---|
| `parts/` | 模型權重 `uma-s-1p1.pt` 的分塊 00–04 |
| `references/` | 元素參考能量，fairchem 載入模型時需要 |
| `install.py` | 找齊三個 repo 的分塊，合併、核對校驗碼，並放進 fairchem 的快取 |
| `LICENSE`、`USE_POLICY.md` | 授權條款與使用規範 |

## 安裝

把三個 repo 下載到同一個資料夾，再執行 part1 的 `install.py`。在 Linux 或 WSL 執行，需要 Python 3.8 以上，不用安裝其他套件：

```bash
git clone --depth 1 https://github.com/chihyu-wang-tsmc/UMA-checkpoint-part1
git clone --depth 1 https://github.com/chihyu-wang-tsmc/UMA-checkpoint-part2
git clone --depth 1 https://github.com/chihyu-wang-tsmc/UMA-checkpoint-part3
cd UMA-checkpoint-part1
python3 install.py
```

用網頁的 Download ZIP 也可以：把三個 ZIP 解壓縮到同一個資料夾，資料夾名稱不用改，再執行 part1 裡的 `install.py`。

模型會放到 `~/.cache/fairchem`，已有的檔案不會被覆蓋。過程約需 4 GB 空間。

## 在 tsfinder 使用

`HF_HUB_OFFLINE=1` 會讓程式只用本機檔案，不連線到 HuggingFace：

```bash
export HF_HUB_OFFLINE=1
uv run --no-sync --with fairchem-core==2.21.0 python -m tsfind.cli search rxn4_ring6_open_33 --surface uma --device cuda --out out/uma
```

要先在同一個 `--out` 跑過 `endpoints`。`fairchem-core` 請用 2.21.0。

## 來源與授權

| 項目 | 內容 |
|---|---|
| 來源 | HuggingFace [facebook/UMA](https://huggingface.co/facebook/UMA)，版本 `8ef2cf78aad94956227a2dc7d59051a73b4a35ce` |
| SHA-256（合併後的權重） | `07068e9c76702ca173d13155095f2117c1b327ec228557e64cd2709c777b824a` |
| 授權 | FAIR Chemistry License v1，全文在 `LICENSE` |

- 使用這些檔案就要遵守 `LICENSE` 和 `USE_POLICY.md`。
- 再提供給別人時，要沿用同樣的條款，並附上 `LICENSE`。
- 發表研究結果時，要註明使用了這個模型。

各分塊的 SHA-256 在各 repo 的 `SHA256SUMS`。
