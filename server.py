#!/usr/bin/env python3
import base64, threading, time
from datetime import datetime
import os, json, sqlite3, base64, re, mimetypes
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse, unquote
from pathlib import Path

DATA_DIR = Path(os.environ.get('DATA_DIR', '/data'))
WEB_DIR = Path('/app/www')
UPLOAD_DIR = DATA_DIR / 'uploads'
BACKUP_DIR = DATA_DIR / 'backups'
DB_PATH = DATA_DIR / 'chef.db'
DATA_DIR.mkdir(parents=True, exist_ok=True)
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
BACKUP_DIR.mkdir(parents=True, exist_ok=True)

def connect():
    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.execute('CREATE TABLE IF NOT EXISTS app_data (id INTEGER PRIMARY KEY CHECK(id=1), recipes_json TEXT NOT NULL, updated_at TEXT DEFAULT CURRENT_TIMESTAMP)')
    conn.execute("INSERT OR IGNORE INTO app_data (id, recipes_json) VALUES (1, '[]')")
    return conn

def normalize_image(value):
    if not isinstance(value, str) or not value.startswith('data:image/'):
        return value
    match = re.match(r'^data:image/(png|jpeg|jpg|webp|gif);base64,([A-Za-z0-9+/=\r\n]+)$', value)
    if not match:
        return ''
    ext = 'jpg' if match.group(1) in ('jpeg','jpg') else match.group(1)
    try:
        raw = base64.b64decode(match.group(2), validate=False)
        if len(raw) > 8 * 1024 * 1024:
            return ''
        name = __import__('hashlib').sha256(raw).hexdigest() + '.' + ext
        path = UPLOAD_DIR / name
        if not path.exists(): path.write_bytes(raw)
        return 'uploads/' + name
    except Exception:
        return ''

ID_RE = re.compile(r'^[A-Za-z0-9_-]{1,64}$')
MARK = DATA_DIR / 'iniciado'

def number(value):
    try:
        n = float(value)
        if n != n or abs(n) > 1e9: return 0
        return int(n) if n.is_integer() else n
    except Exception:
        return 0

def normalize_recipe(recipe):
    item = dict(recipe)
    if 'imagem' in item:
        original = item['imagem']
        item['imagem'] = normalize_image(original)
        if original and item['imagem'] == '': raise ValueError('foto')
    if 'tags' in item:
        tags = item['tags'] if isinstance(item['tags'], list) else []
        item['tags'] = [t.strip()[:40] for t in tags if isinstance(t, str) and t.strip()]
    for key in ('tempo','tempoFogo','tempoDescanso','porcoes','kcalPorPorcao','classificacao'):
        if key in item: item[key] = number(item[key])
    return item

def change(recipe_id, recipe=None, base=None):
    """Grava (ou apaga, se recipe=None) só uma receita, dentro de uma transação."""
    conn = connect()
    try:
        conn.commit()
        conn.execute('BEGIN IMMEDIATE')
        items = json.loads(conn.execute('SELECT recipes_json FROM app_data WHERE id=1').fetchone()[0])
        pos = next((i for i, r in enumerate(items) if r.get('id') == recipe_id), None)
        if recipe is None:
            if pos is not None: items.pop(pos)
        else:
            current = None if pos is None else items[pos].get('atualizadoEm')
            conflict = (pos is None and base is not None) or (pos is not None and current != base)
            if conflict:
                conn.rollback()
                return False
            if pos is None: items.append(recipe)
            else: items[pos] = recipe
        conn.execute('UPDATE app_data SET recipes_json=?, updated_at=CURRENT_TIMESTAMP WHERE id=1',
                     (json.dumps(items, ensure_ascii=False, separators=(',',':')),))
        conn.commit()
        MARK.touch()
        return True
    finally:
        conn.close()

BACKUP_RE = re.compile(r'^cadernochef_\d{4}-\d{2}-\d{2}(_\d{4})?\.json$')
KEEP_BACKUPS = 14

def make_backup(manual=False):
    """Grava um arquivo .json com todas as receitas e fotos. Nunca grava backup vazio."""
    conn = connect()
    try:
        items = json.loads(conn.execute('SELECT recipes_json FROM app_data WHERE id=1').fetchone()[0])
    finally:
        conn.close()
    if not items: return None
    for r in items:
        img = r.get('imagem')
        if isinstance(img, str) and img.startswith('uploads/'):
            f = UPLOAD_DIR / Path(img).name
            if f.is_file():
                mime = mimetypes.guess_type(f.name)[0] or 'image/jpeg'
                r['imagem'] = 'data:%s;base64,%s' % (mime, base64.b64encode(f.read_bytes()).decode())
    now = datetime.now()
    name = 'cadernochef_%s%s.json' % (now.strftime('%Y-%m-%d'), now.strftime('_%H%M') if manual else '')
    tmp = BACKUP_DIR / (name + '.tmp')
    tmp.write_text(json.dumps({'recipes': items, 'exportadoEm': now.isoformat()}, ensure_ascii=False), encoding='utf-8')
    tmp.replace(BACKUP_DIR / name)
    for old in sorted(BACKUP_DIR.glob('cadernochef_*.json'), reverse=True)[KEEP_BACKUPS:]:
        old.unlink()
    return name

def list_backups():
    out = []
    for f in sorted(BACKUP_DIR.glob('cadernochef_*.json'), reverse=True):
        if BACKUP_RE.match(f.name):
            st = f.stat()
            out.append({'name': f.name, 'size': st.st_size, 'modified': datetime.fromtimestamp(st.st_mtime).isoformat()})
    return out

def backup_loop():
    while True:
        try: make_backup()
        except Exception as e: print('Erro no backup automático:', e)
        time.sleep(3600)

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs): super().__init__(*args, directory=str(WEB_DIR), **kwargs)
    def send_response(self, code, message=None):
        self._has_cc = False
        super().send_response(code, message)
    def send_header(self, keyword, value):
        if keyword.lower() == 'cache-control': self._has_cc = True
        super().send_header(keyword, value)
    def end_headers(self):
        if not getattr(self, '_has_cc', False): super().send_header('Cache-Control', 'no-cache')  # página sempre revalidada
        super().end_headers()
    def send_json(self, code, obj):
        payload=json.dumps(obj, ensure_ascii=False).encode('utf-8')
        self.send_response(code); self.send_header('Content-Type','application/json; charset=utf-8'); self.send_header('Content-Length',str(len(payload))); self.send_header('Cache-Control','no-store'); self.end_headers(); self.wfile.write(payload)
    def do_GET(self):
        parsed=urlparse(self.path)
        if parsed.path.rstrip('/').endswith('/api/recipes'):
            with connect() as conn:
                row=conn.execute('SELECT recipes_json FROM app_data WHERE id=1').fetchone()
            try: recipes=json.loads(row[0])
            except Exception: recipes=[]
            if recipes: MARK.touch()
            return self.send_json(200, {'recipes':recipes, 'novo': not MARK.exists()})
        if parsed.path.endswith('/config.js'):
            try: opts = json.loads((DATA_DIR / 'options.json').read_text(encoding='utf-8'))
            except Exception: opts = {}
            body = ('window.HA_ADDON_CONFIG=' + json.dumps({'groq_api_key': str(opts.get('groq_api_key') or '').strip()}) + ';').encode()
            self.send_response(200); self.send_header('Content-Type', 'application/javascript; charset=utf-8')
            self.send_header('Content-Length', str(len(body))); self.end_headers(); self.wfile.write(body); return
        if parsed.path.rstrip('/').endswith('/api/backups'):
            return self.send_json(200, {'backups': list_backups()})
        if '/api/backups/' in parsed.path:
            name = unquote(parsed.path.rsplit('/', 1)[1])
            f = BACKUP_DIR / name
            if not BACKUP_RE.match(name) or not f.is_file(): return self.send_error(404)
            data = f.read_bytes()
            self.send_response(200); self.send_header('Content-Type', 'application/json'); self.send_header('Content-Length', str(len(data)))
            self.send_header('Content-Disposition', 'attachment; filename="%s"' % name); self.end_headers(); self.wfile.write(data); return
        if '/uploads/' in parsed.path:
            name=Path(unquote(parsed.path.split('/uploads/',1)[1])).name
            path=UPLOAD_DIR/name
            if not path.is_file(): return self.send_error(404)
            data=path.read_bytes(); mime=mimetypes.guess_type(name)[0] or 'application/octet-stream'
            self.send_response(200); self.send_header('Content-Type',mime); self.send_header('Content-Length',str(len(data))); self.send_header('Cache-Control','public, max-age=86400'); self.end_headers(); self.wfile.write(data); return
        if parsed.path == '/health': return self.send_json(200, {'ok':True})
        if parsed.path == '/': self.path='/index.html'
        return super().do_GET()
    def recipe_id(self):
        parts = urlparse(self.path).path.rstrip('/').split('/')
        if len(parts) >= 3 and parts[-3:-1] == ['api','recipes'] and ID_RE.match(parts[-1]): return parts[-1]
        return None
    def do_PUT(self):
        rid = self.recipe_id()
        if not rid: return self.send_error(404)
        try:
            length=int(self.headers.get('Content-Length','0'))
            if length > 40*1024*1024: return self.send_json(413, {'error':'Payload muito grande'})
            body=json.loads(self.rfile.read(length) or b'{}')
            recipe=normalize_recipe(body['recipe'])
            if recipe.get('id') != rid: raise ValueError('id')
            if not change(rid, recipe, body.get('base')): return self.send_json(409, {'error':'conflito'})
            return self.send_json(200, {'recipe':recipe})
        except Exception as e:
            print('Erro ao salvar:', e)
            return self.send_json(400, {'error':'Não foi possível salvar a receita'})
    def do_POST(self):
        if not urlparse(self.path).path.rstrip('/').endswith('/api/backups'): return self.send_error(404)
        try:
            name = make_backup(manual=True)
            if not name: return self.send_json(400, {'error': 'Não há receitas para salvar'})
            return self.send_json(200, {'name': name})
        except Exception as e:
            print('Erro ao criar backup:', e)
            return self.send_json(500, {'error': 'Não foi possível criar o backup'})
    def do_DELETE(self):
        rid = self.recipe_id()
        if not rid: return self.send_error(404)
        try:
            change(rid)
            return self.send_json(200, {'ok':True})
        except Exception as e:
            print('Erro ao excluir:', e)
            return self.send_json(500, {'error':'Não foi possível excluir'})
    def log_message(self, fmt, *args): print('%s - %s' % (self.address_string(), fmt % args))

if __name__ == '__main__':
    connect().close()
    threading.Thread(target=backup_loop, daemon=True).start()
    ThreadingHTTPServer(('0.0.0.0', 8099), Handler).serve_forever()
