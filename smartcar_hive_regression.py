"""
[하이브 레이크하우스 분산 데이터 기반 소득 예측 회귀 모델링]
PyHive (HDFS / Hive) + Statsmodels + Scikit-Learn
작성: DMDG 출판부
"""

import pandas as pd
import numpy as np
import statsmodels.api as sm
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score
from pyhive import hive

HIVE_HOST = "localhost"
HIVE_PORT = 10000

def run_hive_regression():
    print("=== [1단계] HDFS 분산 파일시스템 및 HiveServer2 레이크하우스 연결 중... ===")
    conn = hive.Connection(host=HIVE_HOST, port=HIVE_PORT, username="hive")

    query = """
    SELECT car_num, sex, age, marriage, region, job, capacity, year, type, income
    FROM car_income
    """
    print("=== [2단계] Hive 'car_income' 테이블에서 분산 저장 데이터 SQL 쿼리 중... ===")
    df = pd.read_sql(query, conn)
    conn.close()
    print(f"[*] 하이브로부터 수신된 레코드: 총 {len(df):,}건 로드 완료!\n")

    print("=== [3단계] 피처 엔지니어링 및 다중 선형 회귀분석 (OLS) 수행 ===")
    # 독립변수 정의 (배기량, 연령, 연식 및 범주형 원-핫 인코딩)
    X = df[['capacity', 'age', 'year']].copy()
    dummies = pd.get_dummies(df[['sex', 'marriage', 'type']], drop_first=True)
    X = pd.concat([X, dummies], axis=1).astype(float)
    y = df['income'].astype(float)

    # 학습셋 80%, 검증셋 20% 분할
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # OLS 회귀 모델 적합
    X_train_sm = sm.add_constant(X_train)
    ols = sm.OLS(y_train, X_train_sm).fit()

    print("\n[주요 독립변수의 통계적 유의성 (p-value 검증)]")
    for var, pval in ols.pvalues.items():
        sig = "⭐⭐⭐ (극히 유의)" if pval < 0.001 else ("⭐ (유의)" if pval < 0.05 else "(비유의)")
        print(f"  * {var:<15}: p-value = {pval:.4e} {sig}")

    # 테스트셋 평가
    X_test_sm = sm.add_constant(X_test)
    y_pred = ols.predict(X_test_sm)

    r2 = r2_score(y_test, y_pred)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    print(f"\n[최종 AI 모델 성능 평가]")
    print(f"  * 테스트 결정계수 (R^2, 설명력) : {r2:.4f} (약 {r2*100:.1f}%의 소득 변량을 설명)")
    print(f"  * 평균 예측 오차 (RMSE)         : {rmse:.2f} 만원")

if __name__ == "__main__":
    run_hive_regression()
