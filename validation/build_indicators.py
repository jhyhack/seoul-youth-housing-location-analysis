"""
청년안심주택 입지평가 - 원천데이터로부터 7개 지표 + 품질관리 변수 재구축 및 통합데이터셋(v4) 대조

사용법:
    python build_indicators.py <원천데이터 폴더> <master_dong_v4.csv> <출력 폴더>

원천데이터 폴더에 필요한 파일 (팀원 데이터 명세서와 동일):
    bnd_dong_00_2025_2Q.shp (또는 3. 2025년 2분기 기준 행정동 경계/ 하위)
    서울시_등록인구_2019-2026_통합.xlsx
    사업체+및+종사자+밀도(동별)_20261121144635.csv
    청년안심주택_공급현황.xlsx
    지하철역_GEOM.csv
    교육부_대학교 주소기반 좌표정보_20251126.xlsx
    아파트_오피스텔_전월세_실거래가_좌표및역거리완료.csv
    공시지가_2025년.csv
    연속지적도_서울_20251204.zip 또는 AL_D002_11_20251204.zip
    (압축을 푼 AL_D002_11_20251204.shp도 가능)

출력:
    rebuilt_indicators.csv : 426개 행정동 재구축 값
    comparison.csv         : 변수별 일치 현황
"""
import sys, os, zipfile, tempfile
import numpy as np, pandas as pd, geopandas as gpd

SRC, MASTER, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
P = lambda f: os.path.join(SRC, f)


def find_input(*names):
    for name in names:
        path = P(name)
        if os.path.isfile(path):
            return path
    raise FileNotFoundError(f"원천데이터 폴더 {SRC!r}에 다음 파일이 없습니다: {', '.join(names)}")


m = pd.read_csv(MASTER)

# 0. 행정동 경계 (서울 426개 동, EPSG:5179)
b = gpd.read_file(find_input(
    '3. 2025년 2분기 기준 행정동 경계/bnd_dong_00_2025_2Q.shp',
    'bnd_dong_00_2025_2Q.shp',
))
b = b[b.ADM_CD.astype(str).str.startswith('11')].to_crs(5179)
b['ADM_CD'] = b.ADM_CD.astype(int)
B = b[['ADM_CD', 'geometry']]

def to_dong(df, x, y, crs=4326):
    g = gpd.GeoDataFrame(df, geometry=gpd.points_from_xy(df[x], df[y]), crs=crs).to_crs(5179)
    return pd.DataFrame(gpd.sjoin(g, B, predicate='within', how='left').drop(columns='geometry'))

def buffer_ratio(pts, r):
    buf = pts.buffer(r, quad_segs=32).union_all()   # 원 근사 해상도: 통합데이터셋과 동일(사분원당 32분할)
    return pd.Series((b.geometry.intersection(buf).area / b.geometry.area).values, index=b.ADM_CD.values)

out = m[['ADM_CD', '자치구', '행정동']].copy().set_index('ADM_CD')
norm = lambda s: s.str.replace('.', '·', regex=False)

# X1 청년인구(20~39세, 2025Q4, 내외국인 계)
p = pd.read_excel(P('서울시_등록인구_2019-2026_통합.xlsx'), '통합데이터')
q = p[(p.연도 == 2025) & (p.분기 == '4분기') & (p.항목 == '계')].copy()
GU, cur, gus = set(m.자치구), None, []
for d in q.동별:
    if d in GU or d == '합계':
        cur = d
    gus.append(cur)
q['구'] = gus
q = q[(q.동별 != q.구) & (q.구 != '합계')]
q['동별'] = norm(q.동별.astype(str))
q.loc[q.동별.isin(['신설동', '용두동']) & (q.구 == '동대문구'), '동별'] = '용신동'   # 통합 행정동
q['v'] = pd.to_numeric(q.등록인구, errors='coerce')
young = q[q.연령별.isin(['20~24세', '25~29세', '30~34세', '35~39세'])].groupby(['구', '동별']).v.sum()
key = list(zip(out.자치구, out.행정동))
out['X1_청년인구'] = young.reindex(key).values

# X2 청년 천 명당 기존 공급 세대수 (2025년까지 모집한 단지)
s = pd.read_excel(P('청년안심주택_공급현황.xlsx'))
u = to_dong(s[s.모집연도 <= 2025].drop_duplicates('단지ID'), 'X좌표', 'Y좌표')
a = u.groupby('ADM_CD').agg(단지수=('단지ID', 'size'), 세대수=('총세대수', 'sum'))
out['공급_단지수'] = a.단지수.reindex(out.index).fillna(0).values
out['공급_총세대수'] = a.세대수.reindex(out.index).fillna(0).values
out['X2_천명당공급'] = out.공급_총세대수 / out.X1_청년인구 * 1000

# X3 지하철역 500m 권역 면적 비율
st = pd.read_csv(P('지하철역_GEOM.csv'))
sg = gpd.GeoDataFrame(st, geometry=gpd.points_from_xy(st.환승역X좌표, st.환승역Y좌표), crs=4326).to_crs(5179)
out['X3_지하철500m'] = buffer_ratio(sg, 500).reindex(out.index).values

# X4 종사자밀도(A) - 서울시 공식 통계 값 그대로
e = pd.read_csv(P('사업체+및+종사자+밀도(동별)_20261121144635.csv'), header=None, skiprows=2)
e.columns = ['a', '구', '동', '사업체', '종사자', '평균', '사업체밀도', '종사밀도A', '인구밀도', '비']
e = e[e.동 != '소계'].copy()
e['동'] = norm(e.동.astype(str))
out['X4_종사자밀도A'] = pd.to_numeric(e.set_index(['구', '동']).종사밀도A, errors='coerce').reindex(key).values

# X5 대학 1km 권역 면적 비율 (대학·전문대학, 폐교 제외, 좌표 중복 제거)
un = pd.read_excel(P('교육부_대학교 주소기반 좌표정보_20251126.xlsx'))
uu = un[(un.학교상태 != '폐교') & un.학교구분.isin(['대학', '전문대학'])].drop_duplicates(['위도', '경도'])
ug = gpd.GeoDataFrame(uu, geometry=gpd.points_from_xy(uu.경도, uu.위도), crs=4326).to_crs(5179)
out['X5_대학1km'] = buffer_ratio(ug, 1000).reindex(out.index).values

# X6 ㎡당 환산월세 중앙값 + 품질관리 변수
#   2025년 계약, 전용 40㎡ 이하, 전세(월세 0) 포함, 완전중복 제거
#   환산월세 = 월세 + 보증금 × 5% ÷ 12
r = pd.read_csv(P('아파트_오피스텔_전월세_실거래가_좌표및역거리완료.csv'), low_memory=False).drop_duplicates()
r = r[(r.dealYear == 2025) & (r.excluUseAr <= 40)].copy()
r = to_dong(r, 'X좌표', 'Y좌표')
r['m2'] = (r.monthlyRent + r.deposit * 0.05 / 12) / r.excluUseAr
f = lambda c: r[c].astype(object).fillna('').astype(str)
# 소재지 = 주택유형 + 법정동 + 지번 (같은 단지가 다른 이름으로 신고된 경우도 하나의 소재지로 봄)
r['site'] = (f('kind') + '_' + f('sggCd') + '_' + f('umdNm') + '_' + f('jibun')).values
g = r.groupby('ADM_CD')
out['월세_거래건수'] = g.size().reindex(out.index).fillna(0).values
out['X6_m2당환산월세'] = g.m2.median().reindex(out.index).values
out['거래_소재지수'] = g.site.nunique().reindex(out.index).values
out['거래_최대집중도_pct'] = g.site.agg(lambda x: x.value_counts(normalize=True).max() * 100).reindex(out.index).values

# X7 대지 공시지가 중앙값 (연속지적도 지목 '대' 필지, 대표점으로 동 배정)
shp = P('AL_D002_11_20251204.shp')
if not os.path.exists(shp):
    archive = find_input('연속지적도_서울_20251204.zip', 'AL_D002_11_20251204.zip')
    tmp = tempfile.mkdtemp()
    with zipfile.ZipFile(archive) as cadastral_zip:
        cadastral_zip.extractall(tmp)
    shp = os.path.join(tmp, 'AL_D002_11_20251204.shp')
c = gpd.read_file(shp, engine='pyogrio')
c['jimok'] = c.A5.astype(str).str[-1]
c = c.set_geometry(c.geometry.representative_point()).to_crs(5179)
c = pd.DataFrame(gpd.sjoin(c, B, predicate='within', how='left').drop(columns='geometry'))
l = pd.read_csv(P('공시지가_2025년.csv'), dtype={'토지코드': str}, encoding='cp949', low_memory=False)
l = l[(l.필지구분명 == '토지') & (l['공시지가(원/㎡)'] > 0)]
x = l.merge(c[['A1', 'jimok', 'ADM_CD']], left_on='토지코드', right_on='A1', how='inner')
d = x[x.jimok == '대'].groupby('ADM_CD')['공시지가(원/㎡)']
out['대지_필지수'] = d.size().reindex(out.index).values
out['X7_대지공시지가_만원'] = d.median().reindex(out.index).values / 1e4

out.reset_index().to_csv(os.path.join(OUT, 'rebuilt_indicators.csv'), index=False, encoding='utf-8-sig')

# 대조
mm = m.set_index('ADM_CD')
pairs = [('X1_청년인구', '청년인구_2025Q4', 0), ('X2_천명당공급', '공급비율_총세대수_천명당', 1e-3),
         ('X3_지하철500m', '지하철_500m_접근성', 1e-4), ('X4_종사자밀도A', '종사자밀도A_명_per_km2', 0.01),
         ('X5_대학1km', '대학_1km_접근성', 1e-4), ('X6_m2당환산월세', '월세_2025_m2당환산월세_중앙값', 1e-3),
         ('X7_대지공시지가_만원', '대지_공시지가_중앙값_만원_m2', 1e-3), ('월세_거래건수', '월세_2025_거래건수', 0),
         ('거래_최대집중도_pct', '거래_최대소재지집중도_pct', 0.1), ('공급_단지수', '공급_단지수', 0)]
rows = []
for new, old, tol in pairs:
    a, o = out[new], mm[old].reindex(out.index)
    both = a.notna() & o.notna()
    diff = (a - o).abs()[both]
    rows.append(dict(재구축=new, 통합데이터셋=old, 비교가능=int(both.sum()),
                     허용오차=tol, 일치=int((diff <= tol).sum()), 최대차이=float(diff.max()),
                     결측불일치=int((a.isna() != o.isna()).sum())))
cmp = pd.DataFrame(rows)
cmp.to_csv(os.path.join(OUT, 'comparison.csv'), index=False, encoding='utf-8-sig')

elig = lambda n, cc: (n >= 10) & (cc <= 80)
e_new = elig(out.월세_거래건수, out.거래_최대집중도_pct.fillna(0))
e_old = elig(mm.월세_2025_거래건수.reindex(out.index).fillna(0), mm.거래_최대소재지집중도_pct.reindex(out.index).fillna(0))
print(cmp.to_string(index=False))
print(f'\n평가 대상: 재구축 {int(e_new.sum())}개 / 통합데이터셋 {int(e_old.sum())}개, 판정 불일치 {int((e_new != e_old).sum())}개')
