# 데이터 출처와 배치

- 2025년 2분기 [SGIS 행정구역 경계](https://www.data.go.kr/data/15129688/fileData.do). SHP·SHX·DBF·PRJ·CPG를 한곳에 둡니다.
- [서울시 연령별 등록인구](https://data.seoul.go.kr/dataList/DT201003A010006/S/2/datasetView.do) 2024·2025년 4분기 팀 통합본과 [사업체·종사자 밀도](https://data.seoul.go.kr/dataList/DT201004C010014/S/2/datasetView.do) 2024년 자료.
- [청년안심주택 모집공고](https://soco.seoul.go.kr/youth/bbs/BMSR00015/list.do?menuNo=400008) 2019~2025년 공급, [지하철역 좌표](https://www.data.go.kr/data/15171250/fileData.do), [교육부 대학 좌표](https://www.data.go.kr/data/15138981/fileData.do).
- [아파트](https://www.data.go.kr/data/15126474/openapi.do) 및 [오피스텔](https://www.data.go.kr/data/15126475/openapi.do) 2025년 전월세 실거래. 전처리 입력에는 팀원이 좌표와 역거리를 추가한 파일을 씁니다.
- [서울시 개별공시지가](https://data.seoul.go.kr/dataList/OA-1180/A/1/datasetView.do) 2025년 기준과 [연속지적도 관련 API](https://www.data.go.kr/data/15056910/openapi.do). 원래 지적도 배포 파일은 AL_D002_11_20251204.zip입니다.

## 실행용 입력

- 이 저장소의 `data/processed/master_dong_v4.csv`는 최종 v6 분석에 사용한 동결 통합 데이터입니다. 행정동별 집계 426행 × 56열이며, 별도 전처리 없이 v6 노트북의 입력으로 사용할 수 있습니다.
- 지도 출력을 원하면 첫 번째 출처의 2025년 2분기 행정동 경계 `bnd_dong_00_2025_2Q`의 SHP·SHX·DBF·PRJ·CPG를 그 위치에 함께 배치합니다.
