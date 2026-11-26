from flask import Flask, redirect, url_for, session, render_template, request
from authlib.integrations.flask_client import OAuth
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
import base64
import os

app = Flask(__name__)
app.secret_key = 'random_secret_key_for_service_b'

oauth = OAuth(app)
oauth.register(
    name='keycloak',
    client_id='service-b',
    client_secret='U6VSOBVx32L8IMeqWgFQTWfJw7vZCDZmix0vQAn5klyBd9uqrfYcpki6ONEcE7TWmzfnirnWlzZZwjyGezvNzU',  # <--- 수정 필수
    server_metadata_url='http://localhost:8080/realms/sso-assignment/.well-known/openid-configuration',
    client_kwargs={'scope': 'openid profile email'}
)

# 서버 마스터 키 (256비트 = 32바이트)
MASTER_KEY = b'12345678901234567890123456789012'

# AES-256 암호화 함수 (랜덤 IV 적용)
def encrypt_api_key(plaintext):
    iv = os.urandom(16)
    cipher = AES.new(MASTER_KEY, AES.MODE_CBC, iv)
    ciphertext = cipher.encrypt(pad(plaintext.encode('utf-8'), AES.block_size))
    return base64.b64encode(iv + ciphertext).decode('utf-8')

# AES-256 복호화 함수
def decrypt_api_key(encrypted_data_b64):
    raw_data = base64.b64decode(encrypted_data_b64)
    iv = raw_data[:16]
    ciphertext = raw_data[16:]
    cipher = AES.new(MASTER_KEY, AES.MODE_CBC, iv)
    return unpad(cipher.decrypt(ciphertext), AES.block_size).decode('utf-8')

fake_db = {}

@app.route('/', methods=['GET', 'POST'])
def index():
    user = session.get('user')
    if not user:
        return redirect(url_for('login'))
        
    user_id = user.get('preferred_username')
    
    if request.method == 'POST':
        raw_secret = request.form.get('api_secret')
        if raw_secret:
            fake_db[user_id] = encrypt_api_key(raw_secret)
        return redirect('/')
        
    encrypted_secret = fake_db.get(user_id)
    decrypted_secret = decrypt_api_key(encrypted_secret) if encrypted_secret else None
        
    return render_template('index.html', user=user, encrypted=encrypted_secret, decrypted=decrypted_secret)

@app.route('/login')
def login():
    return oauth.keycloak.authorize_redirect(url_for('auth', _external=True))

@app.route('/callback')
def auth():
    session['user'] = oauth.keycloak.authorize_access_token().get('userinfo')
    return redirect('/')

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('http://localhost:8080/realms/sso-assignment/protocol/openid-connect/logout?client_id=service-b&post_logout_redirect_uri=http://localhost:5001/')

if __name__ == '__main__':
    app.run(port=5001, debug=True)