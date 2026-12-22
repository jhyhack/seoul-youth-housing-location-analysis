# 원천데이터 목록

`data/raw/`에는 배포 출처를 확인한 서울 426개 행정동의 경계 구성 파일이 있습니다. 나머지 입력은 아래 표에서 출처와 기준 시점을 확인할 수 있습니다. 모형에 사용한 행정동 단위 집계는 [동결 통합 CSV](../processed/master_dong_v4.csv)에서 확인할 수 있습니다.

| 원천 | 제공처·취득 경로 | 기준 시점과 용도 |
|---|---|---|
| 행정동 경계 SHP·SHX·DBF·PRJ·CPG | [국가데이터처 SGIS 배포자료](https://www.data.go.kr/data/15129688/fileData.do) | 2025년 2분기. 배포자료 중 서울 426개 동을 담은 프로젝트 판본을 포함했습니다. 제공 페이지는 이용허락범위 제한 없음으로 표시합니다. |
| 연령별 등록인구 | [서울 열린데이터광장](https://data.seoul.go.kr/dataList/DT201003A010006/S/2/datasetView.do) | 2024·2025년 4분기 비교. 팀의 분기 통합 XLSX에서 20~39세 합산. |
| 청년안심주택 공급 | [서울시 모집공고](https://soco.seoul.go.kr/youth/bbs/BMSR00015/list.do?menuNo=400008) | 2019~2025년 모집 75개 단지. 팀이 정리한 공급현황 XLSX 사용. |
| 사업체·종사자 밀도 | [서울 열린데이터광장](https://data.seoul.go.kr/dataList/DT201004C010014/S/2/datasetView.do) | 2024년 동별 공표 종사자 밀도. |
| 지하철역 좌표 | [서울교통빅데이터플랫폼 파일 목록](https://t-data.seoul.go.kr/dataprovide/trafficdataviewfile.do?data_id=36) · [공공데이터포털 배포 목록](https://www.data.go.kr/data/15171250/fileData.do) | 기준일 미상, 2026-11-19 내려받은 역 좌표로 500m 권역 산정. |
| 대학 주소 기반 좌표 | [교육부·공공데이터포털](https://www.data.go.kr/data/15138981/fileData.do) | 2025-11-26 파일 기준. 대학·전문대학 1km 권역 산정. |
| 전월세 실거래 | [국토교통부 CSV·Excel 다운로드 화면](https://rt.molit.go.kr/pt/xls/xls.do) · [아파트 API](https://www.data.go.kr/data/15126474/openapi.do) · [오피스텔 API](https://www.data.go.kr/data/15126475/openapi.do) | 2025년 계약, 전용 40㎡ 이하. 팀이 좌표·역거리를 붙인 거래 단위 자료로 동별 환산월세 산정. |
| 개별공시지가·연속지적도 | [서울시 공시지가](https://data.seoul.go.kr/dataList/OA-1180/F/1/datasetView.do) · [국토교통부 연속지적도 API 참고](https://www.data.go.kr/data/15056910/openapi.do) | 공시지가 2025-01-01, 지적도 2025-12-01 기준. 필지 고유번호(PNU) 결합. 분석에 사용한 AL_D002_11_20251204.zip의 직접 다운로드 URL은 미확인입니다. |
| 행정동 코드 연계표 | [2021년 연계표 XLSX 첨부 안내](https://www.bigdata-culture.kr/bigdata/user/board/view.do?board_code=notice&search=eyJib2FyZF9jb2RlIjoibm90aWNlIn0%3D&sq=573) | 2021-07-01 판본. 전체필지 공시지가 시나리오 보완. |
| 공공임대 모집공고 | [서울주거포털](https://housing.seoul.go.kr/site/main/sh/publicLease/list) | 공고 표 추출본은 통합 CSV의 `pub_*` 보조 열에 사용. 최종 순위 지표에는 사용하지 않았습니다. |

[전처리 노트북](../../notebooks/preprocess_v4.ipynb)은 팀 입력 파일을 `data/raw/`에서 읽고 `preprocess_output/`에 결과를 저장합니다. 전체 전처리에는 표의 팀 가공 입력과 별도 `공공임대_추출.xlsx`가 필요합니다. 거래 단위 원본과 대용량 ZIP은 각 제공처 및 팀 보관본에서 확보합니다.

