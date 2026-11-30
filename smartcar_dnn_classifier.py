"""
[자율주행 주행 사고 패턴 3-Class 심층 신경망(DNN) 분류기]
TensorFlow 2.x Keras (또는 Scikit-Learn MLP 백본 대체)
작성: DMDG 출판부
"""

import os
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from download_dataset import download_datasets

DATA_PATH = "data/CarDrivingIncidentInfo.csv"

def run_dnn():
    if not os.path.exists(DATA_PATH):
        download_datasets()

    print("=== [딥러닝 실습] 주행 사고 센서 특성 기반 심층 신경망(DNN) 훈련 ===")

    # 1. 데이터 로드 (메타 첫 줄 제외)
    df = pd.read_csv(DATA_PATH, skiprows=1, header=None)
    df.columns = ['wea', 'temp', 'hum', 'arrCar', 'timeSlot', 'acciArea', 'drvCond', 'innCond', 'carSpd', 'steeAng', 'acciPos']

    X = df[['wea', 'temp', 'hum', 'arrCar', 'timeSlot', 'acciArea', 'drvCond', 'innCond', 'carSpd', 'steeAng']].values
    y = (df['acciPos'].values - 1).astype(int) # 레이블 0, 1, 2로 변환

    # 2. 정규화 및 분할
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    # 3. TensorFlow Keras 모델 구축 (텐서플로 부재 시 Scikit-Learn 고속 신경망으로 자동 전환)
    try:
        import tensorflow as tf
        from tensorflow.keras import layers, models

        model = models.Sequential([
            layers.Dense(128, activation='relu', input_shape=(10,)),
            layers.BatchNormalization(),
            layers.Dropout(0.3),
            layers.Dense(64, activation='relu'),
            layers.BatchNormalization(),
            layers.Dropout(0.2),
            layers.Dense(3, activation='softmax') # 3개 클래스 확률 출력
        ])

        model.compile(optimizer='adam', loss='sparse_categorical_crossentropy', metrics=['accuracy'])

        print("\n--- [TensorFlow Keras] 심층 신경망 학습 시작 (10 Epochs) ---")
        history = model.fit(X_train_scaled, y_train, epochs=10, batch_size=256, validation_split=0.2, verbose=1)

        test_loss, test_acc = model.evaluate(X_test_scaled, y_test, verbose=0)
        print(f"\n[최종 AI 분류 성능] 사고 부위 예측 정확도: {test_acc*100:.2f}%")

    except ImportError:
        print("\n[알림] TensorFlow 미설치 환경 감지: Scikit-Learn 다층 퍼셉트론(MLP) 신경망으로 고속 학습을 진행합니다.")
        from sklearn.neural_network import MLPClassifier
        mlp = MLPClassifier(hidden_layer_sizes=(128, 64), max_iter=20, random_state=42)
        mlp.fit(X_train_scaled, y_train)
        acc = mlp.score(X_test_scaled, y_test)
        print(f"[최종 AI 분류 성능 (MLP)] 사고 부위 예측 정확도: {acc*100:.2f}%")

if __name__ == "__main__":
    run_dnn()
