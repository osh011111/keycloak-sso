from flask import Flask, redirect, url_for, session, render_template
from authlib.integrations.flask_client import OAuth
import requests
import yfinance as yf

app = Flask(__name__)
app.secret_key = 'random_secret_key_for_flask'

oauth = OAuth(app)
oauth.register(
    name='keycloak',
    client_id='service-a',
    client_secret='hsA2yKjjiQ8j0w3KrUR2CLg8czglaP0UxBIi4ZMFzP9Tu32RzonjHeSK3kCQCwYaT5c53FPBUa7cSq6exZgmnD',  # <--- 기존 키 유지
    server_metadata_url='http://localhost:8080/realms/sso-assignment/.well-known/openid-configuration',
    client_kwargs={'scope': 'openid profile email'}
)

def get_yf_price(ticker):
    # yfinance: 장 마감/주말에도 직전 종가를 안전하게 가져오기 위해 5일치 중 최신값 사용
    hist = yf.Ticker(ticker).history(period="5d")
    if hist.empty:
        return None
    return float(hist["Close"].iloc[-1])

def get_btc_price():
    # 바이낸스 공식 Spot API: 단일 심볼 현재가 조회
    url = "https://api.binance.com/api/v3/ticker/price"
    res = requests.get(url, params={"symbol": "BTCUSDT"}, timeout=5)
    res.raise_for_status()
    return float(res.json()["price"])

@app.route('/')
def index():
    user = session.get('user')
    indicators = None

    if user:
        indicators = {}

        # 1. 나스닥
        try:
            nasdaq = get_yf_price("^IXIC")
            indicators["나스닥 (NASDAQ)"] = f"{nasdaq:,.2f} pt" if nasdaq else "조회 실패"
        except Exception as e:
            print(f"NASDAQ 조회 에러: {e}")
            indicators["나스닥 (NASDAQ)"] = "조회 실패"

        # 2. 코스피
        try:
            kospi = get_yf_price("^KS11")
            indicators["코스피 (KOSPI)"] = f"{kospi:,.2f} pt" if kospi else "조회 실패"
        except Exception as e:
            print(f"KOSPI 조회 에러: {e}")
            indicators["코스피 (KOSPI)"] = "조회 실패"

        # 3. 삼성전자
        try:
            samsung = get_yf_price("005930.KS")
            indicators["삼성전자 (005930)"] = f"{samsung:,.0f} 원" if samsung else "조회 실패"
        except Exception as e:
            print(f"삼성전자 조회 에러: {e}")
            indicators["삼성전자 (005930)"] = "조회 실패"

        # 4. 비트코인
        try:
            btc_price = get_btc_price()
            indicators["비트코인 (BTC/USDT)"] = f"${btc_price:,.2f}"
        except Exception as e:
            print(f"BTC 조회 에러: {e}")
            indicators["비트코인 (BTC/USDT)"] = "조회 실패"

    return render_template('index.html', user=user, indicators=indicators)

@app.route('/login')
def login():
    redirect_uri = url_for('auth', _external=True)
    return oauth.keycloak.authorize_redirect(redirect_uri)

@app.route('/callback')
def auth():
    token = oauth.keycloak.authorize_access_token()
    session['user'] = token.get('userinfo')
    return redirect('/')

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('http://localhost:8080/realms/sso-assignment/protocol/openid-connect/logout?client_id=service-a&post_logout_redirect_uri=http://localhost:5000/')

if __name__ == '__main__':
    app.run(port=5000, debug=True)