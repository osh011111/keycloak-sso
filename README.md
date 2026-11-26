# Keycloak SSO 기반 금융 웹 서비스 & AES-256 보안 API 금고

Keycloak(OIDC)을 활용하여 두 개의 독립된 웹 서비스에 Single Sign-On(SSO)을 적용하고, AES-256-CBC 암호화로 거래소 API 키를 보호하는 프로젝트입니다.

## 1. 시스템 구성
- **Keycloak IdP (Port 8080):** 중앙 인증 서버 (Realm: `sso-assignment`)
- **Service A (Port 5000):** 실시간 금융 시세 대시보드 (나스닥, 코스피, 삼성전자, 비트코인)
- **Service B (Port 5001):** AES-256-CBC 기반 보안 거래소 API Secret Key 금고

## 2. 필수 라이브러리 설치
```bash
# Service A
pip install Flask Authlib requests yfinance

# Service B
pip install Flask Authlib requests pycryptodome


