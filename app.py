import pandas as pd
import plotly.express as px
import streamlit as st

# 1. 페이지 설정 (항상 맨 처음)
st.set_page_config(page_title="서울 감염병과 날씨 대시보드", layout="wide")

@st.cache_data
def load_data():
    return pd.read_csv("merged.csv")

def filter_data(df, diseases, months, gus):
    f = df.copy()
    if diseases:
        f = f[f["감염병"].isin(diseases)]
    if months:
        f = f[f["월"].isin(range(months[0], months[1] + 1))]
    if gus:
        f = f[f["자치구"].isin(gus)]
    return f

def kpi(f):
    if f.empty:
        return 0, 0.0, 0.0
    total_cases = int(f["발생건수"].sum())
    m_weather = f.groupby(["연도", "월"], as_index=False)[["평균기온", "강수량"]].first()
    avg_temp = round(float(m_weather["평균기온"].mean()), 1)
    avg_rain = round(float(m_weather["강수량"].mean()), 1)
    return total_cases, avg_temp, avg_rain

def make_trend_chart(f):
    m = f.groupby(["감염병", "월"], as_index=False)["발생건수"].sum()
    return px.line(m, x="월", y="발생건수", color="감염병", markers=True, title="월별 발생 건수 추이")

def make_scatter_chart(f):
    return px.scatter(f, x="평균기온", y="발생건수", color="감염병", title="평균기온과 발생 건수 관계")

# 2. 제목 및 데이터 로드
st.title("2025년 서울에서 평균기온과 강수량이 높을수록 수두와 장출혈성대장균감염증 발생 패턴은 어떻게 달라질까?")
df = load_data()

# 3. 사이드바 필터
st.sidebar.header("필터")
all_diseases = sorted(df["감염병"].unique())
selected_diseases = st.sidebar.multiselect("감염병 선택", all_diseases, default=all_diseases)
selected_months = st.sidebar.slider("월 범위", 1, 12, (1, 12))
all_gus = sorted(df["자치구"].unique())
selected_gus = st.sidebar.multiselect("자치구 선택", all_gus, default=all_gus)

filtered = filter_data(df, selected_diseases, selected_months, selected_gus)
if filtered.empty:
    st.warning("선택한 조건에 맞는 데이터가 없습니다. 필터를 다시 선택해 주세요.")
    st.stop()

# 4. KPI 3개
c1, c2, c3 = st.columns(3)
total_cases, avg_temp, avg_rain = kpi(filtered)
c1.metric("총 발생 건수", f"{total_cases:,}건")
c2.metric("월평균 기온", f"{avg_temp}℃")
c3.metric("월평균 강수량", f"{avg_rain}mm")

# 5. 차트 2개
ch1, ch2 = st.columns(2)
with ch1:
    st.plotly_chart(make_trend_chart(filtered), use_container_width=True)
with ch2:
    st.plotly_chart(make_scatter_chart(filtered), use_container_width=True)

# 6. 데이터 보기(접기)
with st.expander("데이터 보기"):
    st.dataframe(filtered, use_container_width=True)
