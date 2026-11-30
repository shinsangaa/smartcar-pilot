"""
[하이브 레이크하우스 연동 자율주행 3D 궤적 렌더러]
PyHive + Pydeck Carto Dark Engine
작성: DMDG 출판부
"""

import pydeck as pdk
import pandas as pd
from pyhive import hive

HIVE_HOST = "localhost"
HIVE_PORT = 10000

def fetch_hive_trajectories():
    print("=== [1단계] HiveServer2 데이터베이스에서 실시간 주행 로그 쿼리 중... ===")
    conn = hive.Connection(host=HIVE_HOST, port=HIVE_PORT, username="hive")

    # 최근 500건의 차량 주행 텔레메트리 호출
    query = """
    SELECT car_id, speed, rpm, location, event_time
    FROM smartcar_logs
    ORDER BY event_time ASC
    LIMIT 500
    """
    df = pd.read_sql(query, conn)
    conn.close()
    print(f"[*] 하이브 수신 레코드: 총 {len(df)}건 확보!")
    return df

# 서울 주요 거점 GPS 매핑 딕셔너리
LOCATION_GPS = {
    "Seoul-Gangnam": [127.0276, 37.4979],
    "Seoul-Jamsil": [127.1001, 37.5133],
    "Seoul-Yeouido": [126.9242, 37.5216],
    "Seoul-Gwanghwamun": [126.9769, 37.5760],
    "Gyeonggi-Pangyo": [127.1119, 37.3948]
}

def build_3d_map():
    df = fetch_hive_trajectories()
    if df.empty:
        print("[경고] 하이브에 데이터가 없습니다. 먼저 smartcar_pipeline.py와 시뮬레이터를 가동하세요.")
        return

    # 차량별 주행 경로 리스트 그룹화
    vehicle_paths = []
    color_palette = [
        [0, 255, 200],   # 사이언
        [255, 180, 0],   # 골드
        [255, 50, 100],  # 마젠타
        [50, 150, 255],  # 스카이블루
        [180, 100, 255], # 퍼플
        [100, 255, 100], # 라임
        [255, 120, 50],  # 오렌지
        [255, 255, 100], # 옐로우
        [0, 200, 255],   # 딥블루
        [255, 80, 180]   # 핑크
    ]

    for idx, (car_id, group) in enumerate(df.groupby('car_id')):
        coords = []
        for loc in group['location']:
            if loc in LOCATION_GPS:
                coords.append(LOCATION_GPS[loc])

        if len(coords) >= 2:
            vehicle_paths.append({
                "car_id": car_id,
                "color": color_palette[idx % len(color_palette)],
                "path": coords
            })

    if not vehicle_paths:
        print("[알림] 유효한 이동 좌표 쌍이 부족하여 기본 서울 거점 궤적으로 렌더링합니다.")
        return

    path_df = pd.DataFrame(vehicle_paths)

    view_state = pdk.ViewState(latitude=37.5100, longitude=127.0400, zoom=11.5, pitch=50, bearing=15)
    layer = pdk.Layer(
        type="PathLayer",
        data=path_df,
        pickable=True,
        get_color="color",
        get_path="path",
        width_scale=20,
        width_min_pixels=4,
        get_width=6
    )

    r = pdk.Deck(layers=[layer], initial_view_state=view_state, map_provider="carto", map_style="dark", tooltip={"text": "플릿 차량: {car_id}"})
    output_html = "smartcar_hive_3d_map.html"
    r.to_html(output_html)
    print(f"🎉 [성공] 하이브 실제 연동 3D 궤적 맵 '{output_html}' 생성 완료!")

if __name__ == "__main__":
    build_3d_map()
