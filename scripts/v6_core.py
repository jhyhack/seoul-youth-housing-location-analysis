"""재구축 데이터에 v6 모형 적용: (A) 기존 정규화 기준·가중치 고정 (B) 정규화 기준·가중치 재산정 → 기존 결과와 비교"""
import sys, numpy as np, pandas as pd
from scipy.stats import spearmanr

CRIT = [("수요·공급", "청년인구_2025Q4", +1, False), ("수요·공급", "공급비율_총세대수_천명당", -1, True),
        ("접근성", "지하철_500m_접근성", +1, False), ("접근성", "종사자밀도A_명_per_km2", +1, True),
        ("접근성", "대학_1km_접근성", +1, False), ("주거비", "월세_2025_m2당환산월세_중앙값", +1, False),
        ("공급여건", "대지_공시지가_중앙값_만원_m2", -1, True)]
COLS = [c for _, c, *_ in CRIT]
MAP = {"X1_청년인구": "청년인구_2025Q4", "X2_천명당공급": "공급비율_총세대수_천명당", "X3_지하철500m": "지하철_500m_접근성",
       "X4_종사자밀도A": "종사자밀도A_명_per_km2", "X5_대학1km": "대학_1km_접근성", "X6_m2당환산월세": "월세_2025_m2당환산월세_중앙값",
       "X7_대지공시지가_만원": "대지_공시지가_중앙값_만원_m2", "월세_거래건수": "월세_2025_거래건수", "거래_최대집중도_pct": "거래_최대소재지집중도_pct"}

def evaluable(df):
    return df[COLS].notna().all(axis=1) & (df["월세_2025_거래건수"].fillna(0) >= 10) & (df["거래_최대소재지집중도_pct"].fillna(100) <= 80)

def fit_ref(df):
    ref = {}
    for _, c, s, lg in CRIT:
        x = np.log1p(df[c].astype(float)) if lg else df[c].astype(float)
        ref[c] = (s, lg, x.quantile(.01), x.quantile(.99))
    return ref

def norm(df, ref):
    N = pd.DataFrame(index=df.index)
    for c, (s, lg, lo, hi) in ref.items():
        x = np.log1p(df[c].astype(float)) if lg else df[c].astype(float)
        n = (x.clip(lo, hi) - lo) / (hi - lo)
        N[c] = n if s > 0 else 1 - n
    return N

def weights(N):
    doms = list(dict.fromkeys(d for d, *_ in CRIT)); cnt = {d: sum(x[0] == d for x in CRIT) for d in doms}
    eq = pd.Series({c: 1 / len(doms) / cnt[d] for d, c, *_ in CRIT})
    cr = N.std() * (1 - N.corr()).sum(); cr = cr / cr.sum()
    return 0.5 * eq + 0.5 * cr

def run(df, ref, w):
    N = norm(df, ref); s = (N[COLS] * w[COLS]).sum(axis=1) * 100
    return pd.DataFrame({"ADM_CD": df.ADM_CD, "자치구": df.자치구, "행정동": df.행정동, "점수": s,
                         "순위": s.rank(ascending=False, method="min").astype(int)})

if __name__ == "__main__":
    MASTER, REBUILT, OUT = sys.argv[1:4]
    m = pd.read_csv(MASTER)
    r = pd.read_csv(REBUILT).rename(columns=MAP)
    E0 = m[evaluable(m)]; E1 = r[evaluable(r)]
    REF0 = fit_ref(E0); W0 = weights(norm(E0, REF0))
    base = run(E0, REF0, W0)
    A = run(E1, REF0, W0)                         # 기존 기준·가중치 고정
    REF1 = fit_ref(E1); W1 = weights(norm(E1, REF1))
    B = run(E1, REF1, W1)                         # 정규화 기준·가중치 재산정

    res = base.merge(A[["ADM_CD", "점수", "순위"]], on="ADM_CD", suffixes=("", "_A"), how="outer") \
              .merge(B[["ADM_CD", "점수", "순위"]].rename(columns={"점수": "점수_B", "순위": "순위_B"}), on="ADM_CD", how="outer")
    res = res.sort_values("순위")
    res.to_csv(f"{OUT}/재구축_v6_순위비교.csv", index=False, encoding="utf-8-sig")

    wt = pd.DataFrame({"기존": W0, "재산정(B)": W1}).mul(100)
    wt["차이(%p)"] = wt["재산정(B)"] - wt["기존"]
    wt.to_csv(f"{OUT}/재구축_v6_가중치비교.csv", encoding="utf-8-sig")
    top = lambda d, k: set(d.nsmallest(k, "순위").ADM_CD)
    print("평가 대상:", len(E0), "→", len(E1), "| 동일 집합:", set(E0.ADM_CD) == set(E1.ADM_CD))
    print(wt.round(4).to_string())
    for lab, col in [("A 고정", "_A"), ("B 재산정", "_B")]:
        sc, rk = res["점수" + col], res["순위" + col]
        print(f"\n[{lab}] 최대 점수차 {(sc - res.점수).abs().max():.2e}, 순위 바뀐 동 {(rk != res.순위).sum()}개, "
              f"Spearman {spearmanr(res.점수, sc)[0]:.6f}, 상위5 동일 {top(base,5)==set(res.nsmallest(5,'순위'+col).ADM_CD)}, "
              f"상위20 동일 {top(base,20)==set(res.nsmallest(20,'순위'+col).ADM_CD)}")
    print(res.head(10)[["자치구", "행정동", "점수", "순위", "점수_A", "순위_A", "점수_B", "순위_B"]].round(4).to_string(index=False))
