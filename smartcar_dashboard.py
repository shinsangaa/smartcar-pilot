"""
[자율주행 AI 자동차 실시간 플릿 관제 웹 대시보드]
Streamlit + PyHive + Plotly
작성: DMDG 출판부
"""

import time
import pandas as pd
import streamlit as st
from pyhive import hive

st.set_page_config(page_title="자율주행 AI 차량 관제 센터", layout="wide", page_icon="🚗")

st.title("🚗 자율주행 AI 자동차 실시간 플릿(Fleet) 모니터링 센터")
st.caption("Apache Hive 레이크하우스 실시간 텔레메트리 쿼리 연동 (3초 자동 갱신)")

HIVE_HOST = "localhost"
HIVE_PORT = 10000

@st.cache_data(ttl=2)
def fetch_telemetry_data():
    try:
        conn = hive.Connection(host=HIVE_HOST, port=HIVE_PORT, username="hive")
        query = """
        SELECT car_id, speed, rpm, location, event_time
        FROM smartcar_logs
        ORDER BY event_time DESC
        LIMIT 50
        """
        df = pd.read_sql(query, conn)
        conn.close()
        return df
    except Exception as e:
        st.error(f"하이브 연결 대기 중: {e}")
        return pd.DataFrame()

# 1. 실시간 데이터 호출
df = fetch_telemetry_data()

if not df.empty:
    # 2. 상단 4대 핵심 KPI 카드
    col1, col2, col3, col4 = st.columns(4)
    avg_spd = df['speed'].mean()
    max_spd = df['speed'].max()
    over_speed_count = len(df[df['speed'] > 100])
    active_cars = df['car_id'].nunique()

    col1.metric("운행 중인 자율주행차", f"{active_cars} 대", "정상 가동")
    col2.metric("평균 주행 속도", f"{avg_spd:.1f} km/h")
    col3.metric("최고 시속", f"{max_spd:.1f} km/h", delta=f"{max_spd-100:.1f} km/h 초과" if max_spd>100 else "규정 준수")
    col4.metric("과속 의심 건수", f"{over_speed_count} 건", delta_color="inverse")

    # 3. 과속 이상 알림 배너
    if over_speed_count > 0:
        st.warning(f"🚨 [경고] 시속 100km를 초과한 과속 위험 주행이 {over_speed_count}건 감지되었습니다! 현장 안전 원격 알림 발송 필요.")

    # 4. 차트 및 실시간 테이블
    c1, c2 = st.columns([1, 1])
    with c1:
        st.subheader("📊 차량별 최근 속도 분포 (km/h)")
        st.bar_chart(df.set_index('car_id')['speed'])
    with c2:
        st.subheader("⚙️ 차량별 엔진/모터 RPM 현황")
        st.line_chart(df.set_index('car_id')['rpm'])

    st.subheader("📋 실시간 수신 텔레메트리 최신 로그")
    st.dataframe(df, use_container_width=True)
else:
    st.info("아직 수신된 데이터가 없습니다. smartcar_pipeline.py를 먼저 실행해 주세요.")

# 3초마다 저절로 화면 새로고침
time.sleep(3)
st.rerun()
