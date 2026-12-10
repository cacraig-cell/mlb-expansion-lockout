"""Small-sample inference helpers.

* ols_fe: OLS with dummy-variable fixed effects, cluster-robust (CR1) SEs.
* wild_cluster_bootstrap: WCR (null-imposed) bootstrap p-value and WCU bootstrap-t CI for one coefficient,
  Rademacher weights (Cameron, Gelbach & Miller 2008 style). Appropriate with ~30 clusters.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def design(df: pd.DataFrame, x: list[str], fe: list[str]) -> tuple[np.ndarray, list[str]]:
    parts = [df[x].astype(float)]
    for f in fe:
        parts.append(pd.get_dummies(df[f].astype(str), prefix=f, drop_first=True, dtype=float))
    X = pd.concat(parts, axis=1)
    X.insert(0, "const", 1.0)
    return X.to_numpy(), list(X.columns)


def _ols(X, y, w=None):
    if w is not None:
        sw = np.sqrt(w)
        X, y = X * sw[:, None], y * sw
    XtX_inv = np.linalg.pinv(X.T @ X)
    b = XtX_inv @ X.T @ y
    return b, XtX_inv, X, y


def cluster_vcov(X, resid, XtX_inv, groups):
    k = X.shape[1]
    meat = np.zeros((k, k))
    ug = pd.unique(groups)
    for g in ug:
        idx = groups == g
        s = X[idx].T @ resid[idx]
        meat += np.outer(s, s)
    n, G = len(resid), len(ug)
    c = G / (G - 1) * (n - 1) / (n - k)
    return c * XtX_inv @ meat @ XtX_inv


def ols_fe(df, y, x, fe=(), cluster=None, weights=None):
    d = df.dropna(subset=[y, *x]).reset_index(drop=True)
    X, names = design(d, list(x), list(fe))
    yy = d[y].to_numpy(float)
    w = d[weights].to_numpy(float) if weights else None
    b, XtX_inv, Xw, yw = _ols(X, yy, w)
    resid = yw - Xw @ b
    if cluster:
        V = cluster_vcov(Xw, resid, XtX_inv, d[cluster].to_numpy())
    else:
        n, k = Xw.shape
        V = XtX_inv * (resid @ resid) / (n - k)
    se = np.sqrt(np.diag(V))
    r2 = 1 - (resid @ resid) / ((yw - yw.mean()) @ (yw - yw.mean()))
    res = pd.DataFrame({"coef": b, "se": se, "t": b / se}, index=names)
    return dict(table=res.loc[list(x)], n=len(d), r2=r2, n_clusters=d[cluster].nunique() if cluster else None,
                data=d, X=X, y=yy, w=w, names=names)


def wild_cluster_bootstrap(fit: dict, var: str, cluster: str, B: int = 1999, seed: int = 20261202,
                           level: float = 0.95) -> dict:
    """WCR p-value for H0: beta_var = 0; WCU bootstrap-t confidence interval."""
    rng = np.random.default_rng(seed)
    d, X, y, w = fit["data"], fit["X"], fit["y"], fit["w"]
    j = fit["names"].index(var)
    groups = d[cluster].to_numpy()
    ug, inv = np.unique(groups, return_inverse=True)
    G = len(ug)
    sw = np.sqrt(w) if w is not None else np.ones(len(y))
    Xw, yw = X * sw[:, None], y * sw

    def fit_t(Xm, ym):
        b, XtX_inv, _, _ = _ols(Xm, ym)
        r = ym - Xm @ b
        V = cluster_vcov(Xm, r, XtX_inv, groups)
        return b, np.sqrt(V[j, j]), r

    b_hat, se_hat, r_u = fit_t(Xw, yw)
    t_hat = b_hat[j] / se_hat
    # restricted model (beta_j = 0)
    Xr = np.delete(Xw, j, axis=1)
    br, *_ = _ols(Xr, yw)
    fitted_r, r_r = Xr @ br, yw - Xr @ br
    fitted_u = Xw @ b_hat
    t_r, t_u = np.empty(B), np.empty(B)
    for i in range(B):
        v = rng.choice([-1.0, 1.0], size=G)[inv]
        b1, s1, _ = fit_t(Xw, fitted_r + r_r * v)
        t_r[i] = b1[j] / s1
        b2, s2, _ = fit_t(Xw, fitted_u + r_u * v)
        t_u[i] = (b2[j] - b_hat[j]) / s2
    p = float(np.mean(np.abs(t_r) >= abs(t_hat)))
    a = (1 - level) / 2
    q_lo, q_hi = np.quantile(t_u, [1 - a, a])
    return dict(coef=float(b_hat[j]), se_cr1=float(se_hat), t=float(t_hat), p_wcr=p,
                ci_lo=float(b_hat[j] - q_lo * se_hat), ci_hi=float(b_hat[j] - q_hi * se_hat), B=B, G=G)
