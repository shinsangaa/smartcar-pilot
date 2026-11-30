"""
[자율주행 AI 자동차 GPS 위도·경도 이상치 정제 스크립트]
작성: DMDG 출판부
"""

import pandas as pd

# 1. 터널 통과 및 센서 튐(Glitch) 현상이 포함된 원천 GPS 시계열 샘플
raw_data = [
    {"car_id": "CAR-001", "timestamp": "2026-11-09 15:00:00", "lat": 37.4979, "lng": 127.0276, "desc": "강남역 출발 (정상)"},
    {"car_id": "CAR-001", "timestamp": "2026-11-09 15:01:00", "lat": 37.5020, "lng": 127.0350, "desc": "역삼역 통과 (정상)"},
    {"car_id": "CAR-001", "timestamp": "2026-11-09 15:02:00", "lat": 0.0000,  "lng": 0.0000,   "desc": "지하차도 센서 신호 끊김 (NULL 좌표)"},
    {"car_id": "CAR-001", "timestamp": "2026-11-09 15:03:00", "lat": 37.5080, "lng": 127.0450, "desc": "선릉역 통과 (정상)"},
    {"car_id": "CAR-001", "timestamp": "2026-11-09 15:04:00", "lat": 89.1234, "lng": 190.5678, "desc": "GPS 신호 이상 튐 노이즈 (범위 이탈)"},
    {"car_id": "CAR-001", "timestamp": "2026-11-09 15:05:00", "lat": 37.5110, "lng": 127.0580, "desc": "삼성역 통과 (정상)"},
]

raw_df = pd.DataFrame(raw_data)

def clean_gps_trajectory(df):
    """
    대한민국 수도권 유효 위도(37.4 ~ 37.7), 경도(126.8 ~ 127.2) 범위를 벗어난
    노이즈 및 결측 좌표를 정밀 제거하고 시간순으로 정렬합니다.
    """
    valid_mask = (df['lat'].between(37.4, 37.7)) & (df['lng'].between(126.8, 127.2))
    cleaned_df = df[valid_mask].sort_values(by='timestamp').reset_index(drop=True)
    return cleaned_df

if __name__ == "__main__":
    print("=== [자율주행차 GPS 원천 데이터 정제 파이프라인] ===")
    print(f"[*] 원천 텔레메트리 GPS 수신 건수: {len(raw_df)}건\n")
    print("--- [정제 전: 이상 노이즈 좌표 포함 원본] ---")
    print(raw_df[['timestamp', 'lat', 'lng', 'desc']])

    cleaned_df = clean_gps_trajectory(raw_df)

    print("\n--- [정제 후: 서울 수도권 정상 주행 궤적 필터링 완료] ---")
    print(cleaned_df[['timestamp', 'lat', 'lng', 'desc']])
    print(f"\n[결과] 결측치/이상치 {len(raw_df) - len(cleaned_df)}건 제거 완료, 유효 궤적 {len(cleaned_df)}건 확보 성공!")
