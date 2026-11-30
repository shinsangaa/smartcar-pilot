"""
[자율주행 AI 자동차 10대 플릿 3D 공간 궤적 시각화 스크립트]
Pydeck + CartoCDN Dark-Matter 3D WebGL Engine (API 키 불필요)
작성: DMDG 출판부
"""

import pydeck as pdk
import pandas as pd

# 1. 서울 & 수도권 10대 자율주행 차량 주행 궤적 (CAR-001 ~ CAR-010)
trajectory_data = [
    {
        "car_id": "CAR-001",
        "route_name": "강남-삼성 테헤란로 순환",
        "color": [0, 255, 200, 240], # 네온 사이언
        "path": [
            [127.0276, 37.4979], # 강남역
            [127.0350, 37.5020], # 역삼역
            [127.0450, 37.5080], # 선릉역
            [127.0580, 37.5110], # 삼성역
            [127.0800, 37.5150], # 종합운동장
            [127.1001, 37.5133]  # 잠실역
        ],
        "tooltip_info": "🛣️ [CAR-001] 강남-삼성 테헤란로 순환 궤적"
    },
    {
        "car_id": "CAR-002",
        "route_name": "여의도 금융로-마포대교",
        "color": [255, 180, 0, 240], # 네온 골드
        "path": [
            [126.9242, 37.5216], # 여의도역
            [126.9320, 37.5250], # 여의나루역
            [126.9400, 37.5350], # 마포대교 북단
            [126.9500, 37.5400], # 공덕역
            [126.9550, 37.5500]  # 아현역
        ],
        "tooltip_info": "🛣️ [CAR-002] 여의도 금융로-마포대교 궤적"
    },
    {
        "car_id": "CAR-003",
        "route_name": "광화문-종로 역사도심",
        "color": [255, 50, 100, 240], # 네온 마젠타
        "path": [
            [126.9769, 37.5760], # 광화문광장
            [126.9850, 37.5700], # 종각역
            [126.9920, 37.5710], # 종로3가
            [127.0010, 37.5705], # 동대문 DDP
            [127.0080, 37.5650]  # 동대문역사문화공원
        ],
        "tooltip_info": "🛣️ [CAR-003] 광화문-종로 역사도심 궤적"
    },
    {
        "car_id": "CAR-004",
        "route_name": "판교 테크노밸리 셔틀",
        "color": [50, 150, 255, 240], # 네온 스카이블루
        "path": [
            [127.1119, 37.3948], # 판교역
            [127.1050, 37.4010], # 테크노밸리 사거리
            [127.1150, 37.4050], # 봇들공원
            [127.1200, 37.3980], # 화랑공원
            [127.1120, 37.3945]  # 판교역 복귀
        ],
        "tooltip_info": "🛣️ [CAR-004] 판교 테크노밸리 셔틀 궤적"
    },
    {
        "car_id": "CAR-005",
        "route_name": "올림픽대로 고속 순항",
        "color": [0, 255, 128, 240], # 네온 에메랄드
        "path": [
            [126.9700, 37.5150], # 동작대교 남단
            [127.0000, 37.5250], # 반포대교 남단
            [127.0300, 37.5300], # 한남대교 남단
            [127.0600, 37.5280], # 영동대교 남단
            [127.0900, 37.5250]  # 잠실철교 남단
        ],
        "tooltip_info": "🛣️ [CAR-005] 올림픽대로 고속 순항 궤적"
    },
    {
        "car_id": "CAR-006",
        "route_name": "성수 IT밸리-서울숲",
        "color": [255, 100, 255, 240], # 네온 핑크
        "path": [
            [127.0450, 37.5450], # 서울숲역
            [127.0560, 37.5440], # 뚝섬역
            [127.0620, 37.5445], # 성수역 카페거리
            [127.0680, 37.5480], # 건대입구역
            [127.0750, 37.5400]  # 뚝섬유원지
        ],
        "tooltip_info": "🛣️ [CAR-006] 성수 IT밸리-서울숲 궤적"
    },
    {
        "car_id": "CAR-007",
        "route_name": "상암 DMC 자율주행 시범지구",
        "color": [255, 220, 50, 240], # 네온 옐로우
        "path": [
            [126.8900, 37.5780], # 디지털미디어시티역
            [126.8920, 37.5800], # 누리꿈스퀘어
            [126.8850, 37.5750], # 월드컵파크
            [126.8980, 37.5680], # 평화의공원
            [126.9050, 37.5650]  # 하늘공원 입구
        ],
        "tooltip_info": "🛣️ [CAR-007] 상암 DMC 자율주행 시범지구 궤적"
    },
    {
        "car_id": "CAR-008",
        "route_name": "용산 국제업무지구-이태원",
        "color": [255, 120, 0, 240], # 네온 오렌지
        "path": [
            [126.9650, 37.5300], # 용산역
            [126.9750, 37.5340], # 삼각지역
            [126.9850, 37.5350], # 녹사평역
            [126.9940, 37.5345], # 이태원역
            [127.0020, 37.5380]  # 한남동
        ],
        "tooltip_info": "🛣️ [CAR-008] 용산 국제업무지구-이태원 궤적"
    },
    {
        "car_id": "CAR-009",
        "route_name": "송파 위례신도시 순환",
        "color": [150, 100, 255, 240], # 네온 바이올렛
        "path": [
            [127.1250, 37.5050], # 송파역
            [127.1280, 37.4950], # 가락시장
            [127.1350, 37.4850], # 문정 법조타운
            [127.1420, 37.4780], # 장지역 가든파이브
            [127.1480, 37.4750]  # 위례 중앙광장
        ],
        "tooltip_info": "🛣️ [CAR-009] 송파 위례신도시 순환 궤적"
    },
    {
        "car_id": "CAR-010",
        "route_name": "마포-신촌 대학로 자율주행",
        "color": [0, 200, 255, 240], # 네온 아쿠아
        "path": [
            [126.9200, 37.5550], # 홍대입구역
            [126.9360, 37.5560], # 신촌역
            [126.9460, 37.5570], # 이대역
            [126.9550, 37.5580], # 아현역
            [126.9630, 37.5600]  # 충정로역
        ],
        "tooltip_info": "🛣️ [CAR-010] 마포-신촌 대학로 궤적"
    }
]

df_path = pd.DataFrame(trajectory_data)

# 2. 10대 차량 실시간 현재 위치 발광 포인트 (ScatterplotLayer)
current_positions = [
    {"car_id": "CAR-001", "lat": 37.5133, "lng": 127.1001, "speed": 88.5, "color": [0, 255, 200],   "tooltip_info": "🚗 [CAR-001] 잠실역 통과중 | 시속: 88.5 km/h"},
    {"car_id": "CAR-002", "lat": 37.5500, "lng": 126.9550, "speed": 62.0, "color": [255, 180, 0],   "tooltip_info": "🚗 [CAR-002] 아현역 진입중 | 시속: 62.0 km/h"},
    {"car_id": "CAR-003", "lat": 37.5650, "lng": 127.0080, "speed": 45.2, "color": [255, 50, 100],  "tooltip_info": "🚗 [CAR-003] DDP 통과중 | 시속: 45.2 km/h"},
    {"car_id": "CAR-004", "lat": 37.3945, "lng": 127.1120, "speed": 71.0, "color": [50, 150, 255],  "tooltip_info": "🚗 [CAR-004] 판교역 회차중 | 시속: 71.0 km/h"},
    {"car_id": "CAR-005", "lat": 37.5250, "lng": 127.0900, "speed": 94.0, "color": [0, 255, 128],   "tooltip_info": "🚗 [CAR-005] 올림픽대로 질주 | 시속: 94.0 km/h"},
    {"car_id": "CAR-006", "lat": 37.5400, "lng": 127.0750, "speed": 55.4, "color": [255, 100, 255], "tooltip_info": "🚗 [CAR-006] 뚝섬유원지 순환 | 시속: 55.4 km/h"},
    {"car_id": "CAR-007", "lat": 37.5650, "lng": 126.9050, "speed": 48.0, "color": [255, 220, 50],  "tooltip_info": "🚗 [CAR-007] 상암 하늘공원 | 시속: 48.0 km/h"},
    {"car_id": "CAR-008", "lat": 37.5380, "lng": 127.0020, "speed": 68.2, "color": [255, 120, 0],   "tooltip_info": "🚗 [CAR-008] 한남동 방면 | 시속: 68.2 km/h"},
    {"car_id": "CAR-009", "lat": 37.4750, "lng": 127.1480, "speed": 77.1, "color": [150, 100, 255], "tooltip_info": "🚗 [CAR-009] 위례 중앙광장 | 시속: 77.1 km/h"},
    {"car_id": "CAR-010", "lat": 37.5600, "lng": 126.9630, "speed": 51.8, "color": [0, 200, 255],   "tooltip_info": "🚗 [CAR-010] 충정로역 통과 | 시속: 51.8 km/h"}
]
df_points = pd.DataFrame(current_positions)

# 3. 3차원 거점 랜드마크 타워 (ColumnLayer)
landmarks = [
    {"name": "강남 테헤란 밸리", "lat": 37.4979, "lng": 127.0276, "height": 800,  "tooltip_info": "🏛️ [거점 랜드마크] 강남 테헤란 밸리 (기둥: 800m)"},
    {"name": "잠실 롯데타워 거점", "lat": 37.5133, "lng": 127.1001, "height": 1200, "tooltip_info": "🏛️ [거점 랜드마크] 잠실 롯데월드타워 (기둥: 1,200m)"},
    {"name": "여의도 IFC 거점", "lat": 37.5216, "lng": 126.9242, "height": 900,  "tooltip_info": "🏛️ [거점 랜드마크] 여의도 IFC 금융센터 (기둥: 900m)"},
    {"name": "광화문 역사도심", "lat": 37.5760, "lng": 126.9769, "height": 600,  "tooltip_info": "🏛️ [거점 랜드마크] 광화문 세종대로 역사도심 (기둥: 600m)"},
    {"name": "판교 테크노밸리", "lat": 37.3948, "lng": 127.1119, "height": 750,  "tooltip_info": "🏛️ [거점 랜드마크] 판교 AI 테크노밸리 (기둥: 750m)"},
    {"name": "상암 DMC 미디어시티", "lat": 37.5780, "lng": 126.8900, "height": 650, "tooltip_info": "🏛️ [거점 랜드마크] 상암 디지털미디어시티 (기둥: 650m)"}
]
df_landmarks = pd.DataFrame(landmarks)

# 4. 카메라 뷰포트 (서울 전역이 시원하게 보이도록 설정)
view_state = pdk.ViewState(
    latitude=37.5150,
    longitude=127.0200,
    zoom=11.2,
    pitch=48,  # 3D 입체 틸트 각도
    bearing=10 # 살짝 북동쪽을 바라보는 방위각
)

# 5. 3대 레이어 정의
# 레이어 1: 10대 차량 주행선 (PathLayer)
path_layer = pdk.Layer(
    type="PathLayer",
    data=df_path,
    pickable=True,
    get_color="color",
    get_path="path",
    width_scale=20,
    width_min_pixels=4,
    get_width=6
)

# 레이어 2: 10대 차량 실시간 현재 위치 (ScatterplotLayer)
point_layer = pdk.Layer(
    type="ScatterplotLayer",
    data=df_points,
    pickable=True,
    get_position="[lng, lat]",
    get_color="color",
    get_radius=220,
    radius_min_pixels=6,
    radius_max_pixels=14
)

# 레이어 3: 3D 랜드마크 기둥 (ColumnLayer)
column_layer = pdk.Layer(
    type="ColumnLayer",
    data=df_landmarks,
    get_position="[lng, lat]",
    get_elevation="height",
    elevation_scale=1,
    radius=160,
    get_fill_color=[70, 130, 240, 180],
    pickable=True,
    auto_highlight=True
)

# 6. Carto Dark WebGL 엔진 및 undefined 없는 통합 툴팁
r = pdk.Deck(
    layers=[path_layer, point_layer, column_layer],
    initial_view_state=view_state,
    map_provider="carto",
    map_style="dark",
    tooltip={
        "html": "<div style='font-family: sans-serif; font-size: 13px; color: #fff; background-color: #0f172a; padding: 8px 12px; border-radius: 6px; border: 1px solid #38bdf8;'>{tooltip_info}</div>",
        "style": {"color": "white"}
    }
)

# 7. HTML 저장
output_html = "smartcar_3d_trajectory.html"
r.to_html(output_html)
print(f"=== [3D 시각화 완료] 10대 플릿 전역 궤적 '{output_html}' 생성 완료! ===")
print("  * 10대 차량 (CAR-001 ~ CAR-010) 서울 전역 네온 주행선 렌더링")
print("  * 통합 tooltip_info 적용으로 'undefined' 문구 100% 제거 완료")
