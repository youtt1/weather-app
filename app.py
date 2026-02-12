import streamlit as st
import requests
from streamlit_js_eval import get_geolocation

# ==========================================
# 1. 기본 설정 및 CSS 디자인
# ==========================================
st.set_page_config(page_title="나만의 날씨 비서", page_icon="🌙", layout="centered")

st.markdown("""
<style>
    .stApp { background-color: #F8F9FA; }
    
    /* 날씨 카드 디자인 */
    .weather-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 30px;
        border-radius: 20px;
        text-align: center;
        box-shadow: 0 10px 20px rgba(0,0,0,0.2);
        margin-bottom: 20px;
    }
    
    /* 텍스트 스타일 */
    .city-name { font-size: 25px; font-weight: bold; margin-bottom: 10px; }
    .big-emoji { font-size: 100px; margin: 10px 0; text-shadow: 0 5px 10px rgba(0,0,0,0.3); }
    .temp-main { font-size: 60px; font-weight: bold; }
    .feels-like { font-size: 18px; opacity: 0.9; margin-bottom: 15px; }
    .condition-text { font-size: 22px; font-weight: 500; background: rgba(255,255,255,0.2); padding: 5px 15px; border-radius: 15px; display: inline-block;}
    
    /* 정보 박스 그리드 */
    .info-box {
        background-color: white;
        padding: 15px;
        border-radius: 15px;
        text-align: center;
        box-shadow: 0 2px 10px rgba(0,0,0,0.05);
        color: #333;
    }
    .info-label { font-size: 14px; color: #666; }
    .info-value { font-size: 18px; font-weight: bold; color: #333; }
</style>
""", unsafe_allow_html=True)

st.title("🌙 나만의 AI 날씨 비서")
st.write("도시 이름(한글 가능)을 입력하거나 **GPS**를 켜보세요!")

# ==========================================
# 2. 한글-영어 도시 매핑 (Dictionary) [아이디어 8]
# ==========================================
city_map = {
    "서울": "Seoul", "부산": "Busan", "인천": "Incheon", "대구": "Daegu",
    "대전": "Daejeon", "광주": "Gwangju", "수원": "Suwon", "울산": "Ulsan",
    "창원": "Changwon", "고양": "Goyang", "용인": "Yongin", "성남": "Seongnam",
    "청주": "Cheongju", "제주": "Jeju", "전주": "Jeonju", "천안": "Cheonan",
    "아산": "Asan", "포항": "Pohang", "김해": "Gimhae", "진주": "Jinju"
}

# ==========================================
# 3. 사용자 입력 (텍스트 & GPS)
# ==========================================
col1, col2 = st.columns([3, 1])

# GPS 변수 초기화
gps_loc = None

with col1:
    if "search_city" not in st.session_state:
        st.session_state.search_city = "서울"
    city_input = st.text_input("도시 입력 (예: 서울, Busan)", value=st.session_state.search_city)

with col2:
    # [아이디어 8+GPS]
    if st.checkbox("📍 내 위치", help="브라우저 위치 권한을 허용해주세요."):
        gps_loc = get_geolocation()

# ==========================================
# 4. 데이터 요청 및 처리
# ==========================================
if st.button("날씨 확인하기 🔍"):
    # [아이디어 7] 풍선 효과
    st.balloons()

    # 1) 검색어 결정 로직
    search_query = city_input
    
    # GPS가 켜져 있고 좌표가 잡혔다면 좌표를 최우선으로 사용
    if gps_loc and 'coords' in gps_loc:
        lat = gps_loc['coords']['latitude']
        lon = gps_loc['coords']['longitude']
        search_query = f"{lat},{lon}"
        st.success("📡 GPS 좌표로 날씨를 찾습니다!")
    
    # 텍스트 입력인 경우, 한글 딕셔너리 확인
    elif city_input in city_map:
        search_query = city_map[city_input]
        # st.info(f"'{city_input}'을(를) '{search_query}'(으)로 변환하여 검색합니다.")

    # 2) API 요청 (forecast.json 사용 -> 달 모양 포함)
    api_key = st.secrets["WEATHER_API_KEY"]
    # days=1: 오늘 데이터(천문학 포함)만 가져옴
    url = f"http://api.weatherapi.com/v1/forecast.json?key={api_key}&q={search_query}&days=1&aqi=yes&lang=ko"
    
    try:
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            
            # --- 데이터 추출 ---
            # 1. 위치 및 기본 날씨
            loc_name = data['location']['name']
            country = data['location']['country']
            current = data['current']
            
            temp_c = current['temp_c']            # 현재 온도
            feelslike_c = current['feelslike_c']  # [아이디어 9] 체감 온도
            condition = current['condition']['text'] # 날씨 상태
            humidity = current['humidity']        # 습도
            wind_kph = current['wind_kph']        # 바람
            
            # 2. 천문학 정보 (달 모양) [아이디어 10]
            astro = data['forecast']['forecastday'][0]['astro']
            moon_phase = astro['moon_phase']
            
            # --- 이모지 결정 로직 ---
            cond_lower = condition.lower()
            emoji = "🌈"
            if "비" in cond_lower or "rain" in cond_lower: emoji = "☔"
            elif "눈" in cond_lower or "snow" in cond_lower: emoji = "☃️"
            elif "맑음" in cond_lower or "sunny" in cond_lower: emoji = "☀️"
            elif "구름" in cond_lower or "cloud" in cond_lower or "흐림" in cond_lower: emoji = "☁️"
            elif "안개" in cond_lower: emoji = "🌫️"
            elif "번개" in cond_lower: emoji = "⚡"

            # 달 모양 한글 변환 (선택 사항)
            moon_dict = {
                "New Moon": "신월 (안 보임)", "Waxing Crescent": "초승달 🌒",
                "First Quarter": "상현달 🌓", "Waxing Gibbous": "차가는 달 🌔",
                "Full Moon": "보름달 🌕", "Waning Gibbous": "이지러지는 달 🌖",
                "Last Quarter": "하현달 🌗", "Waning Crescent": "그믐달 🌘"
            }
            moon_kr = moon_dict.get(moon_phase, moon_phase)

            # --- 화면 출력 (HTML/CSS 활용) ---
            
            # 1. 메인 날씨 카드
            st.markdown(f"""
            <div class="weather-card">
                <div class="city-name">📍 {loc_name}, {country}</div>
                <div class="big-emoji">{emoji}</div>
                <div class="temp-main">{temp_c}°</div>
                <div class="condition-text">{condition}</div>
                <div class="feels-like">체감온도 {feelslike_c}°</div>
            </div>
            """, unsafe_allow_html=True)

            # [아이디어 5] 온도별 멘트
            if temp_c >= 30:
                st.error("🥵 너무 더워요! 수분을 충분히 섭취하세요.")
            elif temp_c <= 0:
                st.info("🥶 꽁꽁 얼 것 같아요! 따뜻하게 입으세요.")
            elif "비" in condition:
                st.warning("☔ 비가 오네요. 우산을 챙기세요!")
            else:
                st.success("😊 활동하기 딱 좋은 날씨입니다!")

            # [아이디어 6 + 10] 상세 정보 그리드 (습도, 바람, 달)
            st.write("")
            c1, c2, c3 = st.columns(3)
            
            with c1:
                st.markdown(f"""
                <div class="info-box">
                    <div class="info-label">💧 습도</div>
                    <div class="info-value">{humidity}%</div>
                </div>""", unsafe_allow_html=True)
            
            with c2:
                st.markdown(f"""
                <div class="info-box">
                    <div class="info-label">💨 바람</div>
                    <div class="info-value">{wind_kph} km/h</div>
                </div>""", unsafe_allow_html=True)

            with c3:
                st.markdown(f"""
                <div class="info-box">
                    <div class="info-label">🌙 달 모양</div>
                    <div class="info-value">{moon_kr}</div>
                </div>""", unsafe_allow_html=True)

        else:
            st.error("도시를 찾을 수 없어요. 오타를 확인하거나 영어로 입력해보세요!")

    except Exception as e:
        st.error(f"오류 발생: {e}")