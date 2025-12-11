#!/usr/bin/env python3
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from dotenv import load_dotenv
import threading, os
from modules import scheduler, db

# Carregar variáveis de ambiente
load_dotenv()

app = Flask(__name__, static_folder='frontend', static_url_path='')
CORS(app)  # Habilitar CORS para desenvolvimento

def start_scheduler():
    scheduler.start_scheduler()

t = threading.Thread(target=start_scheduler, daemon=True)
t.start()

@app.route('/api/status')
def status():
    s = scheduler.get_status()
    cfg = db.read_config()
    s['config'] = cfg
    return jsonify(s)

@app.route('/api/toggle', methods=['POST'])
def toggle():
    cfg = db.read_config()
    new = not bool(cfg.get('AUTOMATIC_POSTING', False))
    cfg['AUTOMATIC_POSTING'] = new
    cfg['MODE'] = 'auto' if new else 'simulate'
    db.update_config(cfg)
    db.log('info', f'Toggled AUTOMATIC_POSTING -> {new}')
    return jsonify({"ok":True, "activated":new})

@app.route('/api/outbox')
def outbox():
    return jsonify(db.list_outbox())

@app.route('/api/logs')
def logs():
    return jsonify(db.get_logs())

@app.route('/api/config', methods=['GET','POST'])
def config():
    if request.method == 'GET':
        return jsonify(db.read_config())
    else:
        db.update_config(request.json or {})
        return jsonify({"ok":True})

@app.route('/api/metrics')
def metrics():
    return jsonify(db.metrics())

@app.route('/api/check-instagram-session')
def check_instagram_session():
    """Check if Instagram session exists"""
    try:
        from modules import instagram_api
        logged_in = instagram_api.check_session()
        return jsonify({"logged_in": logged_in})
    except Exception as e:
        db.log('error', f'Session check error: {str(e)}')
        return jsonify({"logged_in": False})

@app.route('/api/instagram-login', methods=['POST'])
def instagram_login():
    """Login to Instagram with credentials"""
    try:
        data = request.json or {}
        username = data.get('username', '')
        password = data.get('password', '')
        
        if not username or not password:
            return jsonify({"ok": False, "error": "Username and password required"}), 400
        
        from modules import instagram_api
        success, message = instagram_api.login(username, password)
        
        if success:
            return jsonify({"ok": True, "message": message})
        else:
            return jsonify({"ok": False, "error": message}), 400
    except Exception as e:
        db.log('error', f'Instagram login error: {str(e)}')
        return jsonify({"ok": False, "error": str(e)}), 500

@app.route('/')
def index():
    return send_from_directory('frontend','index.html')

@app.route('/api/posts/<path:filename>')
def served_posts(filename):
    posts_dir = os.path.join(os.path.dirname(__file__), 'storage', 'posts')
    response = send_from_directory(posts_dir, filename)
    if filename.endswith('.svg'):
        response.mimetype = 'image/svg+xml'
    return response

@app.route('/<path:path>')
def static_proxy(path):
    return send_from_directory('frontend', path)

# ===== LISTENER API ENDPOINTS =====

@app.route('/api/listener/status')
def listener_status():
    """Retorna status do listener"""
    try:
        from modules import instagram_listener
        listener = instagram_listener.get_listener()
        return jsonify(listener.get_status())
    except Exception as e:
        db.log('error', f'Listener status error: {str(e)}')
        return jsonify({"error": str(e)}), 500

@app.route('/api/listener/toggle', methods=['POST'])
def listener_toggle():
    """Ativa/desativa listener"""
    try:
        data = request.json or {}
        enabled = data.get('enabled', None)
        
        from modules import instagram_listener
        listener = instagram_listener.get_listener()
        new_state = listener.toggle(enabled)
        
        return jsonify({"ok": True, "enabled": new_state})
    except Exception as e:
        db.log('error', f'Listener toggle error: {str(e)}')
        return jsonify({"ok": False, "error": str(e)}), 500

@app.route('/api/listener/posts')
def listener_posts():
    """Lista posts monitorados"""
    try:
        limit = int(request.args.get('limit', 50))
        posts = db.get_monitored_posts()[:limit]
        return jsonify({"posts": posts, "total": len(db.get_monitored_posts())})
    except Exception as e:
        db.log('error', f'Listener posts error: {str(e)}')
        return jsonify({"error": str(e)}), 500

@app.route('/api/listener/comments')
def listener_comments():
    """Histórico de comentários"""
    try:
        limit = int(request.args.get('limit', 50))
        comments = db.get_comment_history()[:limit]
        return jsonify({"comments": comments, "total": len(db.get_comment_history())})
    except Exception as e:
        db.log('error', f'Listener comments error: {str(e)}')
        return jsonify({"error": str(e)}), 500

@app.route('/api/listener/config', methods=['GET', 'POST'])
def listener_config():
    """Configurar listener"""
    try:
        from modules import instagram_listener
        listener = instagram_listener.get_listener()
        
        if request.method == 'GET':
            return jsonify({
                "config": listener.config,
                "keywords": listener.keywords,
                "hashtags": listener.hashtags
            })
        else:
            data = request.json or {}
            
            # Atualizar configurações
            if 'config' in data:
                listener.config.update(data['config'])
            
            if 'keywords' in data:
                listener.keywords = data['keywords']
            
            if 'hashtags' in data:
                listener.hashtags = data['hashtags']
            
            listener._save_config()
            
            return jsonify({"ok": True})
    except Exception as e:
        db.log('error', f'Listener config error: {str(e)}')
        return jsonify({"ok": False, "error": str(e)}), 500

@app.route('/api/listener/blacklist', methods=['GET', 'POST', 'DELETE'])
def listener_blacklist():
    """Gerenciar blacklist"""
    try:
        if request.method == 'GET':
            return jsonify(db.get_blacklist())
        
        elif request.method == 'POST':
            data = request.json or {}
            username = data.get('username')
            keyword = data.get('keyword')
            
            db.add_to_blacklist(username=username, keyword=keyword)
            return jsonify({"ok": True, "blacklist": db.get_blacklist()})
        
        elif request.method == 'DELETE':
            data = request.json or {}
            username = data.get('username')
            keyword = data.get('keyword')
            
            db.remove_from_blacklist(username=username, keyword=keyword)
            return jsonify({"ok": True, "blacklist": db.get_blacklist()})
    
    except Exception as e:
        db.log('error', f'Blacklist error: {str(e)}')
        return jsonify({"ok": False, "error": str(e)}), 500

@app.route('/api/listener/scan-now', methods=['POST'])
def listener_scan_now():
    """Iniciar scan manual"""
    try:
        from modules import instagram_listener
        listener = instagram_listener.get_listener()
        
        # Executar scan em thread separada para não bloquear
        import threading
        thread = threading.Thread(target=listener.scan_recent_posts)
        thread.start()
        
        return jsonify({"ok": True, "message": "Scan iniciado"})
    except Exception as e:
        db.log('error', f'Scan now error: {str(e)}')
        return jsonify({"ok": False, "error": str(e)}), 500

@app.route('/api/listener/scan-retroactive', methods=['POST'])
def listener_scan_retroactive():
    """Iniciar varredura retroativa"""
    try:
        data = request.json or {}
        days = int(data.get('days', 14))
        
        from modules import instagram_listener
        listener = instagram_listener.get_listener()
        
        # Executar em thread separada
        import threading
        thread = threading.Thread(target=listener.scan_retroactive, args=(days,))
        thread.start()
        
        return jsonify({"ok": True, "message": f"Varredura retroativa de {days} dias iniciada"})
    except Exception as e:
        db.log('error', f'Scan retroactive error: {str(e)}')
        return jsonify({"ok": False, "error": str(e)}), 500

@app.route('/api/listener/comment-manual', methods=['POST'])
def listener_comment_manual():
    """Comentar manualmente em um post"""
    try:
        data = request.json or {}
        post_id = data.get('post_id')
        
        if not post_id:
            return jsonify({"ok": False, "error": "post_id required"}), 400
        
        # Buscar post
        posts = db.get_monitored_posts()
        post = None
        for p in posts:
            if p.get('id') == post_id:
                post = p
                break
        
        if not post:
            return jsonify({"ok": False, "error": "Post not found"}), 404
        
        # Comentar
        from modules import instagram_listener
        listener = instagram_listener.get_listener()
        success = listener._comment_on_post(post)
        
        if success:
            return jsonify({"ok": True, "message": "Comentário postado"})
        else:
            return jsonify({"ok": False, "error": "Falha ao comentar"}), 500
    
    except Exception as e:
        db.log('error', f'Manual comment error: {str(e)}')
        return jsonify({"ok": False, "error": str(e)}), 500

@app.route('/api/listener/metrics')
def listener_metrics():
    """Métricas do listener"""
    try:
        return jsonify(db.get_listener_metrics())
    except Exception as e:
        db.log('error', f'Listener metrics error: {str(e)}')
        return jsonify({"error": str(e)}), 500

@app.route('/api/listener/notifications')
def listener_notifications():
    """Notificações de comentários"""
    try:
        from modules import notifications
        limit = int(request.args.get('limit', 20))
        notifs = notifications.get_notifications(limit)
        return jsonify({"notifications": notifs, "total": len(notifs)})
    except Exception as e:
        db.log('error', f'Notifications error: {str(e)}')
        return jsonify({"error": str(e)}), 500


# ===== LINKEDIN LISTENER ENDPOINTS =====

@app.route('/api/linkedin/status')
def linkedin_status():
    """Status do LinkedIn listener"""
    try:
        from modules import linkedin_listener
        listener = linkedin_listener.get_listener()
        return jsonify(listener.get_status())
    except Exception as e:
        db.log('error', f'LinkedIn status error: {str(e)}')
        return jsonify({"error": str(e)}), 500

@app.route('/api/linkedin/toggle', methods=['POST'])
def linkedin_toggle():
    """Ativar/desativar LinkedIn listener"""
    try:
        from modules import linkedin_listener
        listener = linkedin_listener.get_listener()
        enabled = listener.toggle()
        return jsonify({"ok": True, "enabled": enabled})
    except Exception as e:
        db.log('error', f'LinkedIn toggle error: {str(e)}')
        return jsonify({"ok": False, "error": str(e)}), 500

@app.route('/api/linkedin/login', methods=['POST'])
def linkedin_login():
    """Login no LinkedIn"""
    try:
        data = request.json or {}
        email = data.get('email', '')
        password = data.get('password', '')
        
        if not email or not password:
            return jsonify({"ok": False, "error": "Email and password required"}), 400
        
        from modules import linkedin_listener
        listener = linkedin_listener.get_listener()
        success, message = listener.login(email, password)
        
        if success:
            return jsonify({"ok": True, "message": message})
        else:
            return jsonify({"ok": False, "error": message}), 400
    except Exception as e:
        db.log('error', f'LinkedIn login error: {str(e)}')
        return jsonify({"ok": False, "error": str(e)}), 500

@app.route('/api/linkedin/check-session')
def linkedin_check_session():
    """Verifica se sessão do LinkedIn está ativa"""
    try:
        from modules import linkedin_listener
        listener = linkedin_listener.get_listener()
        logged_in = listener.check_session()
        return jsonify({"logged_in": logged_in})
    except Exception as e:
        return jsonify({"logged_in": False, "error": str(e)})

@app.route('/api/linkedin/posts')
def linkedin_posts():
    """Lista posts monitorados do LinkedIn"""
    try:
        limit = int(request.args.get('limit', 50))
        posts = db.get_linkedin_posts()[:limit]
        return jsonify({"posts": posts, "total": len(posts)})
    except Exception as e:
        db.log('error', f'LinkedIn posts error: {str(e)}')
        return jsonify({"error": str(e)}), 500

@app.route('/api/linkedin/comments')
def linkedin_comments():
    """Lista histórico de comentários do LinkedIn"""
    try:
        limit = int(request.args.get('limit', 50))
        comments = db.get_linkedin_comment_history()[:limit]
        return jsonify({"comments": comments, "total": len(comments)})
    except Exception as e:
        db.log('error', f'LinkedIn comments error: {str(e)}')
        return jsonify({"error": str(e)}), 500

@app.route('/api/linkedin/config', methods=['GET', 'POST'])
def linkedin_config():
    """Configurações do LinkedIn listener"""
    try:
        from modules import linkedin_listener
        listener = linkedin_listener.get_listener()
        
        if request.method == 'POST':
            data = request.json or {}
            new_config = data.get('config', {})
            
            # Atualizar configuração
            listener.config.update(new_config)
            listener._save_config()
            
            return jsonify({"ok": True, "config": listener.config})
        else:
            return jsonify({"config": listener.config})
    except Exception as e:
        db.log('error', f'LinkedIn config error: {str(e)}')
        return jsonify({"error": str(e)}), 500

@app.route('/api/linkedin/blacklist', methods=['GET', 'POST', 'DELETE'])
def linkedin_blacklist():
    """Gerencia blacklist de concorrentes do LinkedIn"""
    try:
        if request.method == 'GET':
            blacklist = db.get_linkedin_blacklist()
            return jsonify(blacklist)
        
        elif request.method == 'POST':
            data = request.json or {}
            user = data.get('user')
            keyword = data.get('keyword')
            
            db.add_to_linkedin_blacklist(user=user, keyword=keyword)
            return jsonify({"ok": True})
        
        elif request.method == 'DELETE':
            data = request.json or {}
            user = data.get('user')
            keyword = data.get('keyword')
            
            db.remove_from_linkedin_blacklist(user=user, keyword=keyword)
            return jsonify({"ok": True})
    except Exception as e:
        db.log('error', f'LinkedIn blacklist error: {str(e)}')
        return jsonify({"error": str(e)}), 500

@app.route('/api/linkedin/scan-now', methods=['POST'])
def linkedin_scan_now():
    """Executa scan manual do LinkedIn"""
    try:
        from modules import linkedin_listener
        import threading
        
        def run_scan():
            listener = linkedin_listener.get_listener()
            listener.scan_recent_posts()
        
        thread = threading.Thread(target=run_scan, daemon=True)
        thread.start()
        
        return jsonify({"ok": True, "message": "LinkedIn scan started"})
    except Exception as e:
        db.log('error', f'LinkedIn scan error: {str(e)}')
        return jsonify({"ok": False, "error": str(e)}), 500

@app.route('/api/linkedin/comment-manual', methods=['POST'])
def linkedin_comment_manual():
    """Comenta manualmente em post do LinkedIn"""
    try:
        data = request.json or {}
        post_id = data.get('post_id')
        
        if not post_id:
            return jsonify({"ok": False, "error": "post_id required"}), 400
        
        # Buscar post
        posts = db.get_linkedin_posts()
        post = None
        for p in posts:
            if p.get('id') == post_id:
                post = p
                break
        
        if not post:
            return jsonify({"ok": False, "error": "Post not found"}), 404
        
        from modules import linkedin_listener
        listener = linkedin_listener.get_listener()
        success = listener._comment_on_post(post)
        
        if success:
            return jsonify({"ok": True, "message": "Comment posted successfully"})
        else:
            return jsonify({"ok": False, "error": "Failed to post comment"}), 500
    except Exception as e:
        db.log('error', f'LinkedIn manual comment error: {str(e)}')
        return jsonify({"ok": False, "error": str(e)}), 500

@app.route('/api/linkedin/metrics')
def linkedin_metrics():
    """Métricas do LinkedIn listener"""
    try:
        return jsonify(db.get_linkedin_metrics())
    except Exception as e:
        db.log('error', f'LinkedIn metrics error: {str(e)}')
        return jsonify({"error": str(e)}), 500


# ===== REGISTER MODERN ANALYTICS ROUTES =====
try:
    from modules.api_routes import register_analytics_routes
    register_analytics_routes(app)
    db.log('info', 'Modern analytics routes registered')
except Exception as e:
    db.log('warn', f'Analytics routes not available: {str(e)}')


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8000))
    print('Starting HumaniQ Pulse (zero-cost) on port', port)
    print('Dashboard moderno: http://localhost:8000/dashboard.html')
    print('Interface legada: http://localhost:8000/index.html')
    app.run(host='0.0.0.0', port=port, debug=True)
