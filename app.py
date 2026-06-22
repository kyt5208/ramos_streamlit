import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime, timedelta

# 페이지 기본 설정
st.set_page_config(
    page_title="K-Stock 10 대시보드",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 커스텀 CSS 적용 (프리미엄 다크/세련된 테마)
st.markdown("""
<style>
    /* 전체 배경 및 폰트 스타일 */
    .reportview-container {
        background: #0f172a;
        color: #f8fafc;
    }
    /* 카드 디자인 */
    .metric-card {
        background-color: #1e293b;
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 18px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
        margin-bottom: 12px;
        transition: transform 0.2s;
    }
    .metric-card:hover {
        transform: translateY(-2px);
        border-color: #3b82f6;
    }
    /* 커스텀 스타일 타이틀 */
    .main-title {
        font-family: 'Inter', sans-serif;
        background: linear-gradient(90deg, #3b82f6 0%, #8b5cf6 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
        font-size: 2.5rem;
        margin-bottom: 0.5rem;
    }
    .sub-title {
        color: #94a3b8;
        font-size: 1.1rem;
        margin-bottom: 2rem;
    }
</style>
""", unsafe_allow_html=True)

# 10대 주식 메타데이터 정의
STOCKS = {
    "삼성전자": "005930.KS",
    "SK하이닉스": "000660.KS",
    "LG에너지솔루션": "373220.KS",
    "삼성바이오로직스": "207940.KS",
    "현대차": "005380.KS",
    "기아": "000270.KS",
    "셀트리온": "068270.KS",
    "KB금융": "105560.KS",
    "NAVER": "035420.KS",
    "신한지주": "055550.KS"
}

# 데이터 캐싱 함수 (속도 개선)
@st.cache_data(ttl=3600)  # 1시간 동안 캐시 유지
def get_stock_data(ticker, period="1y"):
    try:
        stock = yf.Ticker(ticker)
        df = stock.history(period=period)
        info = stock.info
        return df, info
    except Exception as e:
        return pd.DataFrame(), {}

# 실시간 현재가 요약 정보 가져오기용 (캐시 시간 짧게 설정)
@st.cache_data(ttl=60)
def get_quick_status():
    status_data = {}
    for name, ticker in STOCKS.items():
        try:
            stock = yf.Ticker(ticker)
            # 오늘/어제 데이터 가져오기
            df = stock.history(period="5d")
            if not df.empty:
                current_price = df['Close'].iloc[-1]
                prev_price = df['Close'].iloc[-2] if len(df) > 1 else current_price
                change = current_price - prev_price
                change_pct = (change / prev_price) * 100
                status_data[name] = {
                    "price": current_price,
                    "change": change,
                    "change_pct": change_pct,
                    "ticker": ticker
                }
        except Exception as e:
            status_data[name] = {"price": 0, "change": 0, "change_pct": 0, "ticker": ticker}
    return status_data

# 헤더 섹션
st.markdown('<div class="main-title">📈 K-Stock 10 실시간 분석 대시보드</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">국내 대표 주식 10개 종목의 실시간 데이터와 주가 트렌드를 분석합니다.</div>', unsafe_allow_html=True)

# 데이터 로딩 상태 표시
with st.spinner("최신 주식 정보를 불러오는 중..."):
    quick_status = get_quick_status()

# 1. 요약 카드 행 (Metrics Grid)
st.markdown("### 📊 실시간 주요 종목 현황")
cols = st.columns(5)
stock_names = list(STOCKS.keys())

for idx, name in enumerate(stock_names):
    col = cols[idx % 5]
    data = quick_status.get(name, {"price": 0, "change": 0, "change_pct": 0})
    price = data["price"]
    change = data["change"]
    change_pct = data["change_pct"]
    
    # 등락에 따른 색상 구분
    color = "#ef4444" if change > 0 else ("#3b82f6" if change < 0 else "#94a3b8")
    sign = "+" if change > 0 else ""
    
    with col:
        st.markdown(f"""
        <div class="metric-card">
            <div style="font-size: 0.9rem; color: #94a3b8; font-weight: 600;">{name}</div>
            <div style="font-size: 1.4rem; font-weight: 700; margin: 4px 0;">{price:,.0f} 원</div>
            <div style="font-size: 0.9rem; color: {color}; font-weight: 600;">
                {sign}{change:,.0f}원 ({sign}{change_pct:.2f}%)
            </div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("---")

# 사이드바 설정
st.sidebar.image("https://img.icons8.com/color/96/000000/line-chart.png", width=80)
st.sidebar.markdown("## ⚙️ 분석 설정")

menu = st.sidebar.radio("메뉴 선택", ["🔍 종목 상세 분석", "🔄 종목 간 비교 분석"])

if menu == "🔍 종목 상세 분석":
    st.markdown("## 🔍 종목 상세 분석")
    
    selected_stock = st.sidebar.selectbox("종목 선택", list(STOCKS.keys()))
    period_options = {
        "1개월": "1mo",
        "3개월": "3mo",
        "6개월": "6mo",
        "1년": "1y",
        "3년": "3y",
        "5년": "5y"
    }
    selected_period_label = st.sidebar.selectbox("조회 기간", list(period_options.keys()), index=3)
    selected_period = period_options[selected_period_label]
    
    # 지표 선택
    ma_5 = st.sidebar.checkbox("5일 이동평균선(MA5)", value=True)
    ma_20 = st.sidebar.checkbox("20일 이동평균선(MA20)", value=True)
    ma_60 = st.sidebar.checkbox("60일 이동평균선(MA60)", value=False)
    ma_120 = st.sidebar.checkbox("120일 이동평균선(MA120)", value=False)
    
    ticker = STOCKS[selected_stock]
    df, info = get_stock_data(ticker, selected_period)
    
    if df.empty:
        st.error("데이터를 가져오는 데 실패했습니다. 잠시 후 다시 시도해 주세요.")
    else:
        # 지표 계산
        if ma_5:
            df['MA5'] = df['Close'].rolling(window=5).mean()
        if ma_20:
            df['MA20'] = df['Close'].rolling(window=20).mean()
        if ma_60:
            df['MA60'] = df['Close'].rolling(window=60).mean()
        if ma_120:
            df['MA120'] = df['Close'].rolling(window=120).mean()
            
        # 메인 차트 그리기
        fig = go.Figure()
        
        # 캔들스틱 추가
        fig.add_trace(go.Candlestick(
            x=df.index,
            open=df['Open'],
            high=df['High'],
            low=df['Low'],
            close=df['Close'],
            name="주가 (캔들)",
            increasing_line_color='#ef4444', # 빨간색 양봉
            decreasing_line_color='#3b82f6'  # 파란색 음봉
        ))
        
        # 이동평균선 추가
        if ma_5:
            fig.add_trace(go.Scatter(x=df.index, y=df['MA5'], name="MA5", line=dict(color='#eab308', width=1.5)))
        if ma_20:
            fig.add_trace(go.Scatter(x=df.index, y=df['MA20'], name="MA20", line=dict(color='#ec4899', width=1.5)))
        if ma_60:
            fig.add_trace(go.Scatter(x=df.index, y=df['MA60'], name="MA60", line=dict(color='#10b981', width=1.5)))
        if ma_120:
            fig.add_trace(go.Scatter(x=df.index, y=df['MA120'], name="MA120", line=dict(color='#8b5cf6', width=1.5)))
            
        fig.update_layout(
            title=f"{selected_stock} ({ticker}) 주가 차트 - {selected_period_label} 기준",
            yaxis_title="주가 (원)",
            xaxis_title="날짜",
            template="plotly_dark",
            height=600,
            xaxis_rangeslider_visible=False,
            margin=dict(l=50, r=50, t=80, b=50),
            hovermode="x unified"
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # 거래량 차트
        fig_vol = go.Figure()
        colors = ['#ef4444' if row['Close'] >= row['Open'] else '#3b82f6' for _, row in df.iterrows()]
        fig_vol.add_trace(go.Bar(
            x=df.index,
            y=df['Volume'],
            name="거래량",
            marker_color=colors
        ))
        fig_vol.update_layout(
            title=f"{selected_stock} 거래량 차트",
            yaxis_title="거래량",
            xaxis_title="날짜",
            template="plotly_dark",
            height=250,
            margin=dict(l=50, r=50, t=50, b=50),
        )
        st.plotly_chart(fig_vol, use_container_width=True)
        
        # 상세 통계 및 기업 정보
        col_info, col_stat = st.columns(2)
        
        with col_info:
            st.markdown("### 🏢 기업 기본 정보")
            if info:
                st.markdown(f"**회사명**: {info.get('longName', selected_stock)}")
                st.markdown(f"**섹터**: {info.get('sector', '정보 없음')}")
                st.markdown(f"**산업군**: {info.get('industry', '정보 없음')}")
                st.markdown(f"**웹사이트**: [바로가기]({info.get('website', '#')})")
                st.markdown(f"**설명**: {info.get('longBusinessSummary', '설명이 제공되지 않습니다.')[:300]}...")
            else:
                st.write("기업 상세 정보를 불러올 수 없습니다.")
                
        with col_stat:
            st.markdown("### 📊 주요 재무 지표")
            if info:
                market_cap = info.get('marketCap', 0)
                # 한국원화 기준으로 시가총액 포맷팅 (조 단위)
                market_cap_trillion = market_cap / 10**12
                
                metrics_df = pd.DataFrame({
                    "지표": ["시가총액", "PER (배수)", "선행 PER", "PBR (배수)", "배당 수익률 (%)", "52주 최고가", "52주 최저가"],
                    "값": [
                        f"{market_cap_trillion:.2f} 조 원" if market_cap > 0 else "N/A",
                        f"{info.get('trailingPE', 0):.2f}" if info.get('trailingPE') else "N/A",
                        f"{info.get('forwardPE', 0):.2f}" if info.get('forwardPE') else "N/A",
                        f"{info.get('priceToBook', 0):.2f}" if info.get('priceToBook') else "N/A",
                        f"{info.get('dividendYield', 0)*100:.2f} %" if info.get('dividendYield') else "N/A",
                        f"{info.get('fiftyTwoWeekHigh', 0):,.0f} 원" if info.get('fiftyTwoWeekHigh') else "N/A",
                        f"{info.get('fiftyTwoWeekLow', 0):,.0f} 원" if info.get('fiftyTwoWeekLow') else "N/A"
                    ]
                })
                st.dataframe(metrics_df, hide_index=True, use_container_width=True)
            else:
                st.write("재무 지표를 불러올 수 없습니다.")

elif menu == "🔄 종목 간 비교 분석":
    st.markdown("## 🔄 종목 간 수익률 비교 분석")
    st.write("선택한 종목들의 누적 수익률을 비교하여 성과를 분석합니다.")
    
    # 다중 선택
    selected_stocks = st.sidebar.multiselect(
        "비교 대상 종목 선택 (여러 개 선택 가능)", 
        list(STOCKS.keys()), 
        default=["삼성전자", "SK하이닉스", "현대차"]
    )
    
    period_options = {
        "1개월": "1mo",
        "3개월": "3mo",
        "6개월": "6mo",
        "1년": "1y",
        "3년": "3y",
        "5년": "5y"
    }
    selected_period_label = st.sidebar.selectbox("조회 기간", list(period_options.keys()), index=3)
    selected_period = period_options[selected_period_label]
    
    if len(selected_stocks) < 1:
        st.warning("비교 분석을 시작하려면 하나 이상의 종목을 선택해 주세요.")
    else:
        # 데이터 누적 수익률 계산
        comparison_df = pd.DataFrame()
        
        with st.spinner("비교 데이터를 가져오는 중..."):
            for name in selected_stocks:
                ticker = STOCKS[name]
                df, _ = get_stock_data(ticker, selected_period)
                if not df.empty:
                    # 첫날 가격 기준으로 누적 수익률 계산 (Normalized)
                    initial_price = df['Close'].iloc[0]
                    comparison_df[name] = ((df['Close'] - initial_price) / initial_price) * 100
            
        if comparison_df.empty:
            st.error("데이터를 가져오는 데 실패했습니다.")
        else:
            fig_compare = go.Figure()
            for col in comparison_df.columns:
                fig_compare.add_trace(go.Scatter(
                    x=comparison_df.index,
                    y=comparison_df[col],
                    mode='lines',
                    name=col
                ))
                
            fig_compare.update_layout(
                title=f"누적 수익률 비교 (%) - {selected_period_label} 기준",
                yaxis_title="수익률 (%)",
                xaxis_title="날짜",
                template="plotly_dark",
                height=600,
                hovermode="x unified",
                margin=dict(l=50, r=50, t=80, b=50)
            )
            st.plotly_chart(fig_compare, use_container_width=True)
            
            # 비교 요약 테이블
            st.markdown("### 📊 종목별 주요 성과 분석")
            summary_list = []
            for name in comparison_df.columns:
                ret = comparison_df[name].iloc[-1]
                high_ret = comparison_df[name].max()
                low_ret = comparison_df[name].min()
                summary_list.append({
                    "종목명": name,
                    "최종 누적수익률 (%)": f"{ret:.2f}%",
                    "기간 최고수익률 (%)": f"{high_ret:.2f}%",
                    "기간 최저수익률 (%)": f"{low_ret:.2f}%"
                })
            summary_df = pd.DataFrame(summary_list)
            st.dataframe(summary_df, hide_index=True, use_container_width=True)
