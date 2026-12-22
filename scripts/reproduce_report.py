"""Reproduce report Tables 13 and 17, Figure 8, and the employment-density check."""
import argparse
from pathlib import Path
import json
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from v6_core import CRIT, COLS, evaluable, fit_ref, norm, run, weights

ROOT = Path(__file__).resolve().parents[1]


def classify(row, limits, domains):
    candidates = [domain for domain in domains if row[domain] >= limits[domain]]
    if not candidates:
        return "균형형"
    return domains[max(candidates, key=row.__getitem__)]


def run_checks(master, output):
    output.mkdir(parents=True, exist_ok=True)
    data = pd.read_csv(master)
    eligible = data[evaluable(data)].copy()
    ref = fit_ref(eligible)
    normalized = norm(eligible, ref)
    combined = weights(normalized)
    baseline = run(eligible, ref, combined).sort_values("순위")
    domains = list(dict.fromkeys(domain for domain, *_ in CRIT))
    achievement = baseline.copy()
    for domain in domains:
        cols = [col for group, col, *_ in CRIT if group == domain]
        achievement[domain] = normalized[cols].mul(combined[cols]).sum(axis=1) / combined[cols].sum() * 100
    limits = achievement[domains].mean() + achievement[domains].std()
    types = {"수요·공급": "대규모 수요형", "주거비": "고임대료형", "공급여건": "저지가형"}
    top10 = achievement.head(10).copy()
    top10["유형"] = top10.apply(classify, axis=1, args=(limits, types))
    top10.round(2).to_csv(output / "표13_상위후보_영역달성률.csv", index=False, encoding="utf-8-sig")

    outcome = eligible["공급_단지수"].gt(0).astype(int)
    without_supply = [column for column in COLS if column != COLS[1]]
    scaled = StandardScaler().fit_transform(normalized[without_supply])
    coefs = LogisticRegression(max_iter=1000).fit(scaled, outcome).coef_[0]
    regression = pd.Series(coefs, index=without_supply).clip(lower=0)
    regression = regression / regression.sum() * (1 - combined[COLS[1]])
    regression[COLS[1]] = combined[COLS[1]]
    ahp_raw = pd.Series({COLS[0]: .042, COLS[2]: .126, COLS[3]: .048, COLS[5]: .086 + .087})
    ahp = combined.copy()
    ahp.loc[ahp_raw.index] = ahp_raw / ahp_raw.sum() * combined.loc[ahp_raw.index].sum()

    comparisons = []
    baseline_top = set(baseline.head(20)["ADM_CD"])
    for name, weight in {"최종": combined, "전문가 AHP 차용": ahp, "회귀계수 기반": regression}.items():
        ranking = run(eligible, ref, weight).sort_values("순위")
        aligned = ranking.set_index("ADM_CD").loc[baseline["ADM_CD"], "순위"]
        comparisons.append({
            "가중치 방식": name,
            "상위 5개 동": " · ".join(ranking.head(5)["행정동"]),
            "최종 상위 20 유지": len(baseline_top & set(ranking.head(20)["ADM_CD"])),
            "스피어만 순위상관": round(spearmanr(baseline["순위"], aligned).statistic, 3),
            **{f"X{i} 가중치(%)": round(weight[col] * 100, 1) for i, col in enumerate(COLS, 1)},
        })
    table17 = pd.DataFrame(comparisons)
    table17.to_csv(output / "표17_대안가중치.csv", index=False, encoding="utf-8-sig")

    reported = eligible[COLS[3]]
    direct = eligible["종사자밀도_직접계산_명_per_km2"]
    alternative = eligible.assign(**{COLS[3]: direct})
    alt_ref = fit_ref(alternative)
    alt_rank = run(alternative, alt_ref, weights(norm(alternative, alt_ref))).sort_values("순위")
    density = {
        "10% 이상 차이(직접 계산값 기준)": int((reported.div(direct).sub(1).abs() >= .1).sum()),
        "공표값/직접 계산값 최소": round(reported.div(direct).min(), 2),
        "공표값/직접 계산값 최대": round(reported.div(direct).max(), 2),
        "밀도 순위상관": round(spearmanr(reported, direct).statistic, 4),
        "상위 5 유지": len(set(baseline.head(5)["ADM_CD"]) & set(alt_rank.head(5)["ADM_CD"])),
        "상위 20 유지": len(baseline_top & set(alt_rank.head(20)["ADM_CD"])),
    }
    (output / "종사자밀도_대체검증.json").write_text(json.dumps(density, ensure_ascii=False, indent=2), encoding="utf-8")
    print(top10[["행정동", "유형"]].to_string(index=False))
    print(limits.round(1).to_dict())
    print(table17.to_string(index=False))
    print(density)
    return achievement, top10, limits


def draw_figure(achievement, top10, limits, geojson, output):
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    from matplotlib.collections import PolyCollection
    for font in ("Malgun Gothic", "NanumGothic", "Noto Sans CJK KR", "AppleGothic"):
        if any(item.name == font for item in font_manager.fontManager.ttflist):
            plt.rcParams["font.family"] = font
            break
    colors = {"대규모 수요형": "#2468ad", "고임대료형": "#b44c28", "균형형": "#30805f", "저지가형": "#6d538f"}
    types = top10.set_index("ADM_CD")["유형"].to_dict()
    rank_by_code = top10.set_index("ADM_CD")["순위"].to_dict()
    features = json.loads(geojson.read_text(encoding="utf-8-sig"))["features"]
    fig, (map_ax, chart) = plt.subplots(1, 2, figsize=(13, 6))
    polygons, fills = [], []
    for feature in features:
        code = int(feature["properties"]["ADM_CD"])
        geometry = feature["geometry"]
        parts = [geometry["coordinates"]] if geometry["type"] == "Polygon" else geometry["coordinates"]
        for polygon in parts:
            polygons.append(polygon[0])
            fills.append(colors.get(types.get(code), "#eaeaea"))
        if code in types:
            largest = max(parts, key=lambda polygon: len(polygon[0]))
            vertices = np.asarray(largest[0])[:, :2]
            x, y = (vertices.min(axis=0) + vertices.max(axis=0)) / 2
            map_ax.text(x, y, str(rank_by_code[code]), fontsize=8, ha="center", va="center",
                        bbox={"boxstyle": "circle,pad=.18", "facecolor": "white", "edgecolor": "none"})
    map_ax.add_collection(PolyCollection(polygons, facecolors=fills, edgecolors="#ffffff", linewidths=.35))
    map_ax.autoscale()
    map_ax.set_aspect("equal")
    map_ax.set_axis_off()
    map_ax.set_title("상위 10개 동의 공간 분포")
    x, y = "수요·공급", "주거비"
    chart.scatter(achievement[x], achievement[y], s=13, alpha=.35, color="#777777")
    for domain, group in top10.groupby("유형"):
        chart.scatter(group[x], group[y], label=domain, color=colors[domain], s=54)
        for row in group.to_dict("records"):
            chart.annotate(str(row["순위"]), (row[x], row[y]), xytext=(4, 3), textcoords="offset points")
    chart.axvline(limits[x], color="#555555", linestyle="--", linewidth=.8)
    chart.axhline(limits[y], color="#555555", linestyle="--", linewidth=.8)
    chart.set(xlabel="수요·공급 달성률 (%)", ylabel="주거비 달성률 (%)", title="평균 + 1표준편차 기준과 후보 유형")
    chart.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(output / "그림8_상위동_분포와_유형.png", dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--master", type=Path, default=ROOT / "data/processed/master_dong_v4.csv")
    parser.add_argument("--geojson", type=Path, default=ROOT / "v6_output/입지적합도_행정동.geojson")
    parser.add_argument("--output", type=Path, default=ROOT / "supplement_output")
    args = parser.parse_args()
    all_dongs, top, limits = run_checks(args.master, args.output)
    if args.geojson.is_file():
        draw_figure(all_dongs, top, limits, args.geojson, args.output)
    else:
        print("그림 8을 생성하려면 v6 노트북을 실행해 지도 GeoJSON을 만든 뒤 다시 실행하세요.")
