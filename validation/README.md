# 검증 자료

- `추가검증_결과정리.md`는 검증 범위와 허용오차를 기록합니다. 거래 주소에 새 좌표를 부여하는 단계는 검증 범위 밖입니다.
- `재구축_지표_426개동.csv`는 팀이 별도로 계산한 지표입니다. `재구축_v6_순위비교.csv`와 `재구축_v6_가중치비교.csv`는 기존 모형과의 저장 비교본입니다.
- `수작업검증_워크북.xlsx`는 제출본의 작성자 메타데이터를 제거한 사본입니다.
- 저장된 독립 재구축 입력으로 순위·가중치를 다시 비교하려면 저장소 루트에서 아래를 실행합니다.

```sh
mkdir validation_output
python scripts/v6_core.py data/processed/master_dong_v4.csv validation/재구축_지표_426개동.csv validation_output
```

원천부터 독립 지표를 재구축하는 `build_indicators.py`에는 공개 경계 외에도 팀 가공 입력이 필요합니다. 입력 종류는 스크립트 머리말과 [원천데이터 안내](../data/raw/README.md)를 참고하세요.
