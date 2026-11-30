"""
[자율주행 AI 자동차 제원 기반 소득 예측 회귀분석]
작성: DMDG 출판부
"""

import os
import pandas as pd
import numpy as np
import statsmodels.api as sm
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score
from download_dataset import download_datasets

DATA_PATH = "data/CarMaster2Income.txt"

def run_regression():
    if not os.path.exists(DATA_PATH):
        download_datasets()

    print("=== [머신러닝 실습] 차량 제원 기반 소득 예측 회귀 모델링 ===")
    df = pd.read_csv(DATA_PATH, sep='|', encoding='utf-8')

    # 독립변수 정의 (배기량, 연령, 연식 및 범주형 원-핫 인코딩)
    X = df[['capacity', 'age', 'year']].copy()
    dummies = pd.get_dummies(df[['sex', 'marriage', 'type']], drop_first=True)
    X = pd.concat([X, dummies], axis=1).astype(float)
    y = df['income'].astype(float)

    # 학습셋 80%, 검증셋 20% 분할
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # OLS 다중 회귀 모델 적합
    X_train_sm = sm.add_constant(X_train)
    ols = sm.OLS(y_train, X_train_sm).fit()

    print("\n[주요 독립변수의 p-value (유의성 검증)]")
    print(ols.pvalues)

    # 테스트셋 평가
    X_test_sm = sm.add_constant(X_test)
    y_pred = ols.predict(X_test_sm)

    r2 = r2_score(y_test, y_pred)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    print(f"\n[모델 성능] 테스트 R^2 (설명력): {r2:.4f} | RMSE: {rmse:.2f} 만원")

if __name__ == "__main__":
    run_regression()
