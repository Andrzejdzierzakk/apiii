"""HRP z ustaloną „stałą częścią” (fixed-core) — wycięte bez zmian z legacy/beat_and_drop_pro.py (projekt użytkownika, warstwa L3)."""
from typing import Dict, List
import numpy as np
import pandas as pd

def shrunk_covariance(returns: pd.DataFrame) -> pd.DataFrame:
    """Ledoit-Wolf shrunk covariance. Falls back to sample cov if sklearn absent."""
    try:
        from sklearn.covariance import LedoitWolf
        lw = LedoitWolf().fit(returns.dropna().values)
        return pd.DataFrame(lw.covariance_, index=returns.columns, columns=returns.columns)
    except Exception:
        return returns.cov()


def _corr_from_cov(cov: pd.DataFrame) -> pd.DataFrame:
    d = np.sqrt(np.diag(cov.values))
    denom = np.outer(d, d)
    denom[denom == 0] = 1e-12
    return pd.DataFrame(cov.values / denom, index=cov.index, columns=cov.columns)


def _quasi_diag(link: np.ndarray) -> List[int]:
    """Dendrogram leaf order (seriation) -- Lopez de Prado 2016."""
    link = link.astype(int)
    sort_ix = pd.Series([link[-1, 0], link[-1, 1]])
    num_items = link[-1, 3]
    while sort_ix.max() >= num_items:
        sort_ix.index = range(0, sort_ix.shape[0] * 2, 2)
        df0 = sort_ix[sort_ix >= num_items]
        i, j = df0.index, df0.values - num_items
        sort_ix[i] = link[j, 0]
        sort_ix = pd.concat([sort_ix, pd.Series(link[j, 1], index=i + 1)]).sort_index()
        sort_ix.index = range(sort_ix.shape[0])
    return sort_ix.tolist()


def _ivp(cov: np.ndarray) -> np.ndarray:
    ivp = 1.0 / np.diag(cov)
    return ivp / ivp.sum()


def _cluster_var(cov: np.ndarray, items: List[int]) -> float:
    sub = cov[np.ix_(items, items)]
    w = _ivp(sub).reshape(-1, 1)
    return (w.T @ sub @ w).item()  # numpy>=2: float() na macierzy 1x1 rzuca TypeError


def _recursive_bisection(cov: np.ndarray, sort_ix: List[int]) -> pd.Series:
    w = pd.Series(1.0, index=sort_ix)
    clusters = [sort_ix]
    while clusters:
        clusters = [
            c[i:j]
            for c in clusters
            for i, j in ((0, len(c) // 2), (len(c) // 2, len(c)))
            if len(c) > 1
        ]
        for i in range(0, len(clusters), 2):
            c0, c1 = clusters[i], clusters[i + 1]
            v0, v1 = _cluster_var(cov, c0), _cluster_var(cov, c1)
            alpha = 1.0 - v0 / (v0 + v1)
            w[c0] *= alpha
            w[c1] *= 1.0 - alpha
    return w


def hrp_weights(returns: pd.DataFrame, linkage_method: str = "ward") -> pd.Series:
    """Full HRP: shrunk cov -> distance -> linkage -> seriation -> bisection."""
    from scipy.cluster.hierarchy import linkage

    cov = shrunk_covariance(returns)
    corr = _corr_from_cov(cov)
    dist = np.sqrt(np.clip(0.5 * (1.0 - corr.values), 0.0, 1.0))

    link = linkage(dist[np.triu_indices_from(dist, k=1)], method=linkage_method)
    order = _quasi_diag(link)
    w = _recursive_bisection(cov.values, order)
    w.index = [cov.index[i] for i in w.index]
    return w.sort_index() / w.sum()


def apply_cluster_variance_cap(
    weights: pd.Series,
    cov: pd.DataFrame,
    clusters: Dict[str, str],
    cap: float = 0.40,
    max_iter: int = 50,
) -> pd.Series:
    """
    Iteratively enforce: no cluster contributes more than `cap` of portfolio
    variance. Contribution_c = (w_c' S w) / (w' S w) with w_c the weight vector
    masked to cluster c.

    This, not a hardcoded 'max 3 per sector' rule, is what actually controls
    concentration -- sector labels are a poor proxy for co-movement.
    """
    w = weights.copy().astype(float)
    S = cov.loc[w.index, w.index].values

    for _ in range(max_iter):
        wv = w.values
        port_var = float(wv @ S @ wv)
        if port_var <= 0:
            break

        contrib = {}
        for cl in set(clusters.values()):
            mask = np.array([clusters.get(a, "?") == cl for a in w.index], dtype=float)
            wc = wv * mask
            contrib[cl] = float(wc @ S @ wv) / port_var

        over = {c: v for c, v in contrib.items() if v > cap}
        if not over:
            break

        for cl, v in over.items():
            scale = cap / v
            idx = [a for a in w.index if clusters.get(a, "?") == cl]
            w[idx] *= scale

        w = w / w.sum()  # renormalise; freed weight redistributes pro rata

    return w


def hrp_free_capital_weights(
    returns: pd.DataFrame,
    core_weights: Dict[str, float],
    clusters: Dict[str, str],
    cap: float = 0.40,
) -> pd.Series:
    """
    FIXED-CORE HRP.

    `core_weights` are positions you will not sell (large embedded gains, 19%
    tax on realisation). They enter the covariance and the cluster-cap test at
    their ACTUAL weights but receive no allocation. HRP then distributes only
    the remaining free capital across the tradable sleeve, and the cap test is
    applied to the COMBINED book.

    Returns target weights for the tradable sleeve only.
    """
    core = {k: v for k, v in core_weights.items() if k in returns.columns}
    free_cap = max(0.0, 1.0 - sum(core.values()))
    sleeve = [c for c in returns.columns if c not in core]

    if not sleeve or free_cap <= 0:
        return pd.Series(dtype=float)

    w_sleeve = hrp_weights(returns[sleeve]) * free_cap

    combined = pd.concat([pd.Series(core), w_sleeve])
    cov = shrunk_covariance(returns)
    capped = apply_cluster_variance_cap(combined, cov, clusters, cap=cap)

    # Return only the sleeve legs; core weights are not ours to change here.
    out = capped[sleeve]
    return out
