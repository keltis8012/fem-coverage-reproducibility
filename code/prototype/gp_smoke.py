"""GP-SGPR 冒烟: MechMNIST dispY 场的 PCA 降维 GP。

目的（仅报数）: 训练时长、峰值显存、是否可行。不做网格、不做调参。
配置: PCA-32（在 fit 集上拟合）, 诱导点 1024, 子集 n=10000, 20 次迭代。
"""
import os
import sys
import time

import numpy as np
import torch
import gpytorch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import data as D  # noqa: E402

torch.manual_seed(0); np.random.seed(0)
dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
N = 10000
K = 32
M = 1024
ITERS = 6

t0 = time.time()
Xtr, Xte, Ytr, Yte = D.load_disp(1)
Y = Ytr[:, 1, :]                       # dispY, (60000, 784)
xm, xs = float(Xtr.mean()), float(Xtr.std() + 1e-8)
X = ((Xtr[:N] - xm) / xs).astype(np.float32)
print(f"[data] X={X.shape} Y={Y[:N].shape} ({time.time()-t0:.1f}s)", flush=True)

# ---- PCA-32（在子集上拟合, 只用 fit 部分的概念性做法）----
t1 = time.time()
Yc = Y[:N].astype(np.float32)
mu_y = Yc.mean(0, keepdims=True)
# 用 torch 做 SVD（走 cuBLAS/lapack, 避开 conda numpy 的 MKL 与 torch 的 OMP 冲突）
Yt = torch.from_numpy(Yc).to(dev)
U, S, Vt = torch.linalg.svd(Yt - Yt.mean(0, keepdim=True), full_matrices=False)
P = Vt[:K].T.contiguous()                # (784, K)
Z = ((Yt - Yt.mean(0, keepdim=True)) @ P).cpu().numpy()
S = S.cpu().numpy()
zm, zs = float(Z.mean()), float(Z.std() + 1e-8)
Z = ((Z - zm) / zs).astype(np.float32)
print(f"[pca] K={K} 解释方差 {float((S[:K]**2).sum()/(S**2).sum()*100):.2f}% ({time.time()-t1:.1f}s)", flush=True)

Xt = torch.from_numpy(X[:8000]).to(dev)
Zt = torch.from_numpy(Z[:8000]).to(dev)
Xv = torch.from_numpy(X[8000:]).to(dev)
Zv = torch.from_numpy(Z[8000:]).to(dev)


class GP(gpytorch.models.ApproximateGP):
    def __init__(self, inducing):
        var = gpytorch.variational.CholeskyVariationalDistribution(inducing.size(0))
        vstrat = gpytorch.variational.VariationalStrategy(
            self, inducing, var, learn_inducing_locations=True)
        super().__init__(vstrat)
        self.mean_module = gpytorch.means.ConstantMean()
        self.covar_module = gpytorch.kernels.ScaleKernel(
            gpytorch.kernels.RBFKernel(ard_num_dims=784))

    def forward(self, x):
        return gpytorch.distributions.MultivariateNormal(
            self.mean_module(x), self.covar_module(x))


class MLGP(gpytorch.models.ApproximateGP):
    """多输出: K 个独立 GP 共享输入（用 batch 维度）。"""
    def __init__(self, inducing, k):
        var = gpytorch.variational.CholeskyVariationalDistribution(
            inducing.size(0), batch_shape=torch.Size([k]))
        vstrat = gpytorch.variational.VariationalStrategy(
            self, inducing, var, learn_inducing_locations=True)
        super().__init__(vstrat)
        self.mean_module = gpytorch.means.ConstantMean(batch_shape=torch.Size([k]))
        self.covar_module = gpytorch.kernels.ScaleKernel(
            gpytorch.kernels.RBFKernel(ard_num_dims=784),
            batch_shape=torch.Size([k]))

    def forward(self, x):
        x = x.unsqueeze(0).expand(K, -1, -1)
        return gpytorch.distributions.MultivariateNormal(
            self.mean_module(x), self.covar_module(x))


ind = Xt[torch.randperm(len(Xt))[:M]].clone()
model = MLGP(ind, K).to(dev)
lik = gpytorch.likelihoods.GaussianLikelihood(batch_shape=torch.Size([K])).to(dev)
mll = gpytorch.mlls.VariationalELBO(lik, model, num_data=len(Xt))
opt = torch.optim.Adam([{"params": model.parameters()}, {"params": lik.parameters()}], lr=0.1)
loader = torch.utils.data.DataLoader(
    torch.utils.data.TensorDataset(Xt, Zt), batch_size=512, shuffle=True)

t2 = time.time()
epoch_times = []
try:
    for it in range(ITERS):
        te = time.time()
        model.train(); lik.train()
        tot = 0.0; nb = 0
        for xb, zb in loader:
            opt.zero_grad(set_to_none=True)
            loss = -mll(model(xb), zb.t()).sum() / len(xb)
            loss.backward(); opt.step()
            tot += loss.item(); nb += 1
        epoch_times.append(time.time() - te)
        pk = torch.cuda.max_memory_allocated() / 1e9 if dev.type == "cuda" else 0.0
        print(f"[gp] it{it+1}/{ITERS} loss={tot/nb:.4f} {epoch_times[-1]:.2f}s peak={pk:.3f}GB", flush=True)
except RuntimeError as e:
    print(f"[gp][ERROR] {type(e).__name__}: {str(e)[:300]}", flush=True)

peak = torch.cuda.max_memory_allocated() / 1e9 if dev.type == "cuda" else 0.0
print(f"[gp][summary] iters={len(epoch_times)} "
      f"per_iter_mean={np.mean(epoch_times) if epoch_times else float('nan'):.2f}s "
      f"train_total={time.time()-t2:.1f}s peak_gpu={peak:.3f}GB "
      f"K={K} M={M} n={len(Xt)}", flush=True)
