import streamlit as st
import yfinance as yf
import pandas as pd

# 1. 페이지 설정
st.set_page_config(page_title="나의 통합 자산관리", layout="wide")

# --- 세션 상태 초기화 ---
if 'total_estate' not in st.session_state: st.session_state['total_estate'] = 0
if 'total_stock' not in st.session_state: st.session_state['total_stock'] = 0
if 'total_cash' not in st.session_state: st.session_state['total_cash'] = 0

# ==========================================
# [왼쪽 사이드바] 메뉴
# ==========================================
with st.sidebar:
    st.title("🗂 메뉴")
    
    selected_tab = st.radio(
        "페이지 이동:",
        ["🏠 부동산 관리", "📈 주식 (실시간)", "💰 현금/예적금"]
    )
    
    st.markdown("---") 

    # 자산 요약
    st.subheader("💎 자산 현황")
    total_asset = (st.session_state['total_estate'] + 
                   st.session_state['total_stock'] + 
                   st.session_state['total_cash'])
    
    st.metric("총 자산 합계", f"{total_asset:,.0f} 원")
    st.caption(f"🏠 부동산: {st.session_state['total_estate']/100000000:,.1f}억")
    st.caption(f"📈 주 식: {st.session_state['total_stock']:,.0f}원")
    st.caption(f"💰 현 금: {st.session_state['total_cash']:,.0f}원")

# ==========================================
# [메인 화면]
# ==========================================

# 1. 부동산
if "부동산" in selected_tab:
    st.header("🏠 부동산 자산 관리")
    st.caption("매수가와 현재 시세를 '억 단위'로 입력 (예: 15.5)")

    estate_data = pd.DataFrame([
        {"자산명": "우리집(반포)", "매수가(억)": 15.0, "현재시세(억)": 18.5},
        {"자산명": "오피스텔(판교)", "매수가(억)": 3.0, "현재시세(억)": 3.2},
    ])
    
    df_estate = st.data_editor(estate_data, num_rows="dynamic", use_container_width=True, key="estate")
    
    val_100m = df_estate["현재시세(억)"].sum()
    st.session_state['total_estate'] = val_100m * 100000000
    
    st.info(f"부동산 총액: {val_100m:,.1f}억 원")

# 2. 주식
elif "주식" in selected_tab:
    # 환율 가져오기 (실패 시 비상 대책 가동)
    try:
        usd_data = yf.download("KRW=X", period="1d", progress=False)
        if not usd_data.empty:
            try:
                usd_krw = float(usd_data['Close'].iloc[-1])
            except:
                usd_krw = float(usd_data.iloc[-1]['Close'])
            msg = f"1달러 = {usd_krw:,.0f}원 (실시간)"
        else:
            raise Exception("데이터 없음")
    except:
        usd_krw = 1450.0
        msg = "⚠️ 접속 실패 (임시 환율 1450원 적용)"

    st.header("📈 주식 포트폴리오")
    st.caption(f"환율 정보: {msg}")

    stock_data = pd.DataFrame([
        {"종목코드": "005930.KS", "종목명": "삼성전자", "수량": 50},
        {"종목코드": "AAPL", "종목명": "애플", "수량": 10},
    ])
    
    df_stock = st.data_editor(stock_data, num_rows="dynamic", use_container_width=True, key="stock")
    
    if st.button("🔄 현재가 새로고침"):
        total_val = 0
        res = []
        bar = st.progress(0)
        
        for i, row in df_stock.iterrows():
            code = row['종목코드']
            qty = row['수량']
            name = row['종목명']
            
            if code and qty > 0:
                price = 0
                is_error = False
                
                # 1. 실시간 데이터 시도
                try:
                    data = yf.download(code, period="1d", progress=False)
                    if not data.empty:
                        try:
                            price = float(data['Close'].iloc[-1])
                        except:
                            price = float(data.iloc[-1]['Close'])
                    else:
                        is_error = True
                except:
                    is_error = True
                
                # 2. 실패하면 임시 가격 적용 (테스트용)
                if is_error:
                    if "005930" in code: price = 73000 # 삼성전자 임시가격
                    elif "AAPL" in code: price = 185.0 # 애플 임시가격
                    elif "TSLA" in code: price = 210.0 # 테슬라 임시가격
                    else: price = 10000 # 그 외
                    
                    st.toast(f"⚠️ {name}: 실시간 실패 -> 임시 가격 적용")
                
                # 3. 계산
                if ".KS" in code.upper():
                    val = price * qty
                    p_str = f"{price:,.0f}원"
                    t_str = f"{val:,.0f}원"
                else:
                    val = price * qty * usd_krw
                    p_str = f"${price:,.2f}"
                    t_str = f"${price*qty:,.2f}"
                
                total_val += val
                res.append({"종목": name, "현재가": p_str, "평가액": t_str, "비고": "임시가격" if is_error else "실시간"})
            
            bar.progress((i+1)/len(df_stock))
            
        st.session_state['total_stock'] = total_val
        st.dataframe(pd.DataFrame(res), use_container_width=True)
        st.success("완료! (일부 종목은 임시 가격일 수 있습니다)")
        
    st.metric("주식 총 평가액(원화)", f"{st.session_state['total_stock']:,.0f} 원")

# 3. 현금
elif "현금" in selected_tab:
    st.header("💰 현금 관리")
    
    cash_data = pd.DataFrame([
        {"항목": "청년희망적금", "금액(원)": 5000000},
        {"항목": "비상금CMA", "금액(원)": 2300000},
    ])
    
    df_cash = st.data_editor(cash_data, num_rows="dynamic", use_container_width=True, key="cash")
    
    val_cash = df_cash["금액(원)"].sum()
    st.session_state['total_cash'] = val_cash
    
    st.info(f"현금 총액: {val_cash:,.0f} 원")