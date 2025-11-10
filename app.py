
from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import json, os, datetime
from pathlib import Path
import bcrypt

app = Flask(__name__)
app.secret_key = 'plano_final_secret_v2'
app.permanent_session_lifetime = 60*60*24*30  # 30 days

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / 'data'
DATA_DIR.mkdir(exist_ok=True)
USERS_FILE = DATA_DIR / 'usuarios.json'
LOTES_FILE = DATA_DIR / 'lotes.json'
RESERVAS_FILE = DATA_DIR / 'reservas.json'

def load_json(path):
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding='utf-8'))

def save_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')

# create default users if missing
def ensure_defaults():
    users = load_json(USERS_FILE)
    if not users:
        defaults = [
            {"username":"admin","password":"admin123","rol":"admin"},
            {"username":"cliente1","password":"cliente123","rol":"cliente"}
        ]
        out = []
        for u in defaults:
            pw = u['password'].encode('utf-8')
            hashed = bcrypt.hashpw(pw, bcrypt.gensalt()).decode('utf-8')
            out.append({"username": u['username'], "password": hashed, "rol": u['rol']})
        save_json(USERS_FILE, out)

ensure_defaults()
if not LOTES_FILE.exists():
    # a few sample lotes will be created in data/lotes.json included in zip
    save_json(LOTES_FILE, [])

if not RESERVAS_FILE.exists():
    save_json(RESERVAS_FILE, [])

def current_user():
    return session.get('user')

@app.route('/')
def root():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password','').encode('utf-8')
        users = load_json(USERS_FILE)
        for u in users:
            if u['username']==username and bcrypt.checkpw(password, u['password'].encode('utf-8')):
                session.permanent = True
                session['user'] = username
                session['rol'] = u.get('rol','cliente')
                if u.get('rol')=='admin':
                    return redirect(url_for('admin'))
                return redirect(url_for('mapa'))
        return render_template('login.html', error='Credenciales inválidas')
    return render_template('login.html')

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method=='POST':
        username = request.form.get('username')
        password = request.form.get('password','').encode('utf-8')
        if not username or not password:
            return render_template('register.html', error='Completa todos los campos')
        users = load_json(USERS_FILE)
        if any(u['username']==username for u in users):
            return render_template('register.html', error='Usuario ya existe')
        hashed = bcrypt.hashpw(password, bcrypt.gensalt()).decode('utf-8')
        users.append({'username': username, 'password': hashed, 'rol': 'cliente'})
        save_json(USERS_FILE, users)
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/mapa')
def mapa():
    user = current_user()
    if not user:
        return redirect(url_for('login'))
    return render_template('mapa.html', user=user)

@app.route('/admin')
def admin():
    user = current_user()
    if not user:
        return redirect(url_for('login'))
    users = load_json(USERS_FILE)
    for u in users:
        if u['username']==user and u.get('rol')=='admin':
            return render_template('admin.html', user=user)
    return 'Forbidden', 403

# API endpoints
@app.route('/api/lotes', methods=['GET'])
def api_get_lotes():
    return jsonify(load_json(LOTES_FILE))

@app.route('/api/lotes', methods=['POST'])
def api_add_lote():
    user = current_user()
    if not user:
        return jsonify({'ok':False,'error':'login_required'}),401
    data = request.get_json() or {}
    lotes = load_json(LOTES_FILE)
    new_id = max([l.get('id',0) for l in lotes]) + 1 if lotes else 1
    nuevo = {
        'id': new_id,
        'nombre': data.get('nombre', f'Lote {new_id}'),
        'coordinates': data.get('coordinates', []),
        'estado': 'disponible',
        'altura': int(data.get('altura', 20)),
        'color': data.get('color', '#1abc9c'),
        'reservado_por': None,
        'created_by': user,
        'created_at': datetime.datetime.utcnow().isoformat()+'Z'
    }
    lotes.append(nuevo)
    save_json(LOTES_FILE, lotes)
    return jsonify({'ok':True, 'lote': nuevo})

@app.route('/api/lotes/<int:lote_id>', methods=['PUT'])
def api_update_lote(lote_id):
    user = current_user()
    if not user:
        return jsonify({'ok':False,'error':'login_required'}),401
    data = request.get_json() or {}
    lotes = load_json(LOTES_FILE)
    for l in lotes:
        if l.get('id')==lote_id:
            l.update(data)
            save_json(LOTES_FILE, lotes)
            return jsonify({'ok':True,'lote':l})
    return jsonify({'ok':False,'error':'not_found'}),404

@app.route('/api/lotes/<int:lote_id>', methods=['DELETE'])
def api_delete_lote(lote_id):
    user = current_user()
    if not user:
        return jsonify({'ok':False,'error':'login_required'}),401
    lotes = load_json(LOTES_FILE)
    lotes = [l for l in lotes if l.get('id')!=lote_id]
    save_json(LOTES_FILE, lotes)
    return jsonify({'ok':True})

@app.route('/api/reservar', methods=['POST'])
def api_reservar():
    user = current_user()
    if not user:
        return jsonify({'ok':False,'error':'login_required'}),401
    data = request.get_json() or {}
    lote_id = data.get('lote_id')
    lotes = load_json(LOTES_FILE)
    for l in lotes:
        if l.get('id')==lote_id:
            if l.get('estado')!='disponible':
                return jsonify({'ok':False,'error':'not_available'}),409
            l['estado']='reservado'
            l['reservado_por']=user
            save_json(LOTES_FILE, lotes)
            reservas = load_json(RESERVAS_FILE)
            reservas.append({'lote_id': lote_id, 'usuario': user, 'when': datetime.datetime.utcnow().isoformat()+'Z'})
            save_json(RESERVAS_FILE, reservas)
            return jsonify({'ok':True})
    return jsonify({'ok':False,'error':'not_found'}),404

@app.route('/api/liberar', methods=['POST'])
def api_liberar():
    user = current_user()
    if not user:
        return jsonify({'ok':False,'error':'login_required'}),401
    users = load_json(USERS_FILE)
    role = None
    for u in users:
        if u['username']==user:
            role = u.get('rol','cliente')
    if role!='admin':
        return jsonify({'ok':False,'error':'forbidden'}),403
    data = request.get_json() or {}
    lote_id = data.get('lote_id')
    lotes = load_json(LOTES_FILE)
    for l in lotes:
        if l.get('id')==lote_id:
            l['estado']='disponible'
            l['reservado_por']=None
            save_json(LOTES_FILE, lotes)
            return jsonify({'ok':True})
    return jsonify({'ok':False,'error':'not_found'}),404

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
