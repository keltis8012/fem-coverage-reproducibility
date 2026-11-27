"""MechMNIST 数据加载（流式读 zip -> np.float32 -> npz 缓存）。

术语约定（重要，全项目统一）:
  * **field（场量输出）** = `load_disp()`，即 step12 的位移分量 (dispX, dispY)，每通道 784 站点。
  * **QoI** = 沿某轴取 max/sum/mean —— 例如 `max over steps of psi` 或 `max over sites of dispY`。
  * psi / rxnforce 的 13 列是**加载步轴上的多输出标量**，不是空间场，不能叫 field。

规格（实测，2026-11-26）:
  MNIST_input_files.zip        mnist_img_{train,test}.txt        60k/10k 行 x 784   (输入 28x28)
  FEA_psi_results.zip          summary_psi_{train,test}_all.txt  60k/10k 行 x 13    (13 加载步标量)
  FEA_rxnforce_results.zip     FEA_rxnforce_results/summary_rxn{xy}_{train,test}_all.txt  60k/10k 行 x 13
  FEA_displacement_results_step12.zip
                               summary_disp{x,y}_{train,test}_step12.txt 60k/10k 行 x 784  (场量)

只读 03_data, 不做任何写入。
"""
import os
import zipfile

import numpy as np
import pandas as pd

DATA = r"D:\Paper\FEM\03_data\downloads\mechanical_mnist"
CACHE = r"D:\Paper\FEM\04_prototype\cache"
SMOKE_CACHE = r"D:\Paper\FEM\04_prototype\smoke\cache"   # 之前已构建, 可复用

_IMG = ("MNIST_input_files.zip",
        {"train": "MNIST_input_files/mnist_img_train.txt",
         "test": "MNIST_input_files/mnist_img_test.txt"})
_PSI = ("FEA_psi_results.zip",
        {"train": "summary_psi_train_all.txt",
         "test": "summary_psi_test_all.txt"})
_RXN = ("FEA_rxnforce_results.zip",
        {"train": "FEA_rxnforce_results/summary_rxnx_train_all.txt",
         "test": "FEA_rxnforce_results/summary_rxnx_test_all.txt"})
_DSP = ("FEA_displacement_results_step12.zip",
        {"x_train": "FEA_displacement_results_step12/summary_dispx_train_step12.txt",
         "y_train": "FEA_displacement_results_step12/summary_dispy_train_step12.txt",
         "x_test": "FEA_displacement_results_step12/summary_dispx_test_step12.txt",
         "y_test": "FEA_displacement_results_step12/summary_dispy_test_step12.txt"})


def _read(zpath, member, nrows=None):
    with zipfile.ZipFile(zpath) as z, z.open(member) as f:
        df = pd.read_csv(f, sep=r"\s+", header=None, dtype=np.float32,
                         nrows=nrows, engine="c")
    return df.to_numpy()


def _build(spec, keys=None):
    zname, members = spec
    zp = os.path.join(DATA, zname)
    out = {}
    for k, m in members.items():
        if keys and k not in keys:
            continue
        out[k] = _read(zp, m)
    return out


def _cached(tag, spec, keys=None):
    """读缓存, 缺失则构建。位移场优先复用 smoke/cache 里已解析好的 npz。"""
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, f"mechmnist_{tag}.npz")
    if os.path.exists(p):
        return dict(np.load(p))
    if tag == "disp":
        legacy = os.path.join(SMOKE_CACHE, "mechmnist_disp.npz")
        if os.path.exists(legacy):
            d = dict(np.load(legacy))
            out = {"x_train": d["dxtr"], "y_train": d["dytr"],
                   "x_test": d["dxte"], "y_test": d["dyte"]}
            np.savez(p, **out)
            return out
    out = _build(spec, keys)
    np.savez(p, **out)
    return out


def load_images():
    """-> (Xtr (60000,784), Xte (10000,784)); 值域 [0,255]"""
    d = _cached("img", _IMG)
    return d["train"], d["test"]


def load_psi():
    """-> (Ytr (60000,13), Yte (10000,13)); 13 个加载步的 psi 摘要"""
    d = _cached("psi", _PSI)
    return d["train"], d["test"]


def load_rxnforce():
    """-> (Ytr, Yte) 各 (N,13)"""
    d = _cached("rxn", _RXN)
    return d["train"], d["test"]


def _downsample(field, factor):
    """field: (N, 784) -> (N, 784/factor^2), 2x2 平均降采样（28x28 网格）"""
    if factor == 1:
        return field
    n = field.shape[0]
    g = int(round(np.sqrt(field.shape[1])))          # 28
    assert g * g == field.shape[1], "非正方形网格"
    h = g // factor
    a = field.reshape(n, h, factor, h, factor).mean(axis=(2, 4))
    return a.reshape(n, h * h).astype(np.float32)


def load_disp(factor=1):
    """-> (Xtr, Xte, Ytr, Yte); Y 形状 (N, 2, m), m = 784/factor^2

    通道 0 = dispX, 通道 1 = dispY（加载方向上的竖向位移）。
    """
    d = _cached("disp", _DSP)
    Xtr, Xte = load_images()
    m = 784 // (factor * factor)
    Ytr = np.stack([_downsample(d["x_train"], factor),
                    _downsample(d["y_train"], factor)], axis=1)
    Yte = np.stack([_downsample(d["x_test"], factor),
                    _downsample(d["y_test"], factor)], axis=1)
    assert Ytr.shape == (len(Xtr), 2, m), Ytr.shape
    return Xtr, Xte, Ytr, Yte


def split_indices(n, val_frac=0.15, seed=0):
    """官方 test 固定; 从 train 中切 15% 作 val+cal（对半）。

    返回 (fit_idx, val_idx, cal_idx); 切分种子固定为 seed（默认 0）, 可复现。
    """
    rng = np.random.RandomState(seed)
    idx = rng.permutation(n)
    n_hold = int(round(n * val_frac))          # 60000 -> 9000
    n_val = n_hold // 2                        # 4500
    val_idx = idx[:n_val]
    cal_idx = idx[n_val:n_hold]
    fit_idx = idx[n_hold:]
    return fit_idx, val_idx, cal_idx


if __name__ == "__main__":
    import time
    t0 = time.time()
    Xtr, Xte = load_images()
    Ptr, Pte = load_psi()
    Rtr, Rte = load_rxnforce()
    print("img", Xtr.shape, Xte.shape)
    print("psi", Ptr.shape, Pte.shape, "range", float(Ptr.min()), float(Ptr.max()))
    print("rxn", Rtr.shape, Rte.shape)
    for f in (1, 2):
        _, _, Ytr, Yte = load_disp(f)
        print(f"disp factor={f}: Ytr={Ytr.shape} Yte={Yte.shape}")
    fi, vi, ci = split_indices(len(Xtr))
    print("split fit/val/cal:", len(fi), len(vi), len(ci))
    print(f"elapsed {time.time()-t0:.1f}s")
