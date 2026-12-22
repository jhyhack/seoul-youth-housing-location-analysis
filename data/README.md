# 데이터 출처와 배치

- 2025년 2분기 [SGIS 행정구역 경계](https://www.data.go.kr/data/15129688/fileData.do). SHP·SHX·DBF·PRJ·CPG를 한곳에 둡니다.
- [서울시 연령별 등록인구](https://data.seoul.go.kr/dataList/DT201003A010006/S/2/datasetView.do) 2024·2025년 4분기 팀 통합본과 [사업체·종사자 밀도](https://data.seoul.go.kr/dataList/DT201004C010014/S/2/datasetView.do) 2024년 자료.
- [청년안심주택 모집공고](https://soco.seoul.go.kr/youth/bbs/BMSR00015/list.do?menuNo=400008) 2019~2025년 공급, [지하철역 좌표 원 제공처](https://t-data.seoul.go.kr/dataprovide/trafficdataviewfile.do?data_id=36), [교육부 대학 좌표](https://www.data.go.kr/data/15138981/fileData.do).
- [국토교통부 실거래가 공개시스템](https://rt.molit.go.kr/pt/xls/xls.do)에서 2025년 서울 아파트·오피스텔 전월세 CSV를 조회할 수 있습니다. 전처리 입력에는 팀원이 좌표와 역거리를 추가한 파일을 씁니다.
- [서울시 개별공시지가](https://data.seoul.go.kr/dataList/OA-1180/F/1/datasetView.do) 2025년 기준과 [연속지적도 관련 API](https://www.data.go.kr/data/15056910/openapi.do). 분석에 사용한 지적도는 AL_D002_11_20251204.zip입니다. 링크는 관련 API 안내이며, 이 판본의 직접 다운로드 URL은 미확인입니다.

## 실행용 입력

- 이 저장소의 `data/processed/master_dong_v4.csv`는 최종 v6 분석에 사용한 동결 통합 데이터입니다. 행정동별 집계 426행 × 56열이며, 별도 전처리 없이 v6 노트북의 입력으로 사용할 수 있습니다.
- 지도 출력에 쓰는 서울 행정동 경계 5개 파일은 `data/raw/`에 있습니다. 세부 입력과 기준 시점은 [원천데이터 목록](raw/README.md)을 참고하세요.


