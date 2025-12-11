import os, json, time, uuid
BASE = os.path.join(os.path.dirname(__file__),'..','storage')
CONFIG_FILE = os.path.join(BASE,'config.json')
OUTBOX_FILE = os.path.join(BASE,'outbox.json')
LOG_FILE = os.path.join(BASE,'logs.json')
METRICS_FILE = os.path.join(BASE,'metrics.json')
POSTS_DIR = os.path.join(BASE,'posts')
os.makedirs(POSTS_DIR, exist_ok=True)
os.makedirs(BASE, exist_ok=True)
if not os.path.exists(CONFIG_FILE):
    with open(CONFIG_FILE,'w') as fh:
        json.dump({
            "MODE":"simulate",
            "AUTOMATIC_POSTING": False,
            "INSTAGRAM_STORAGE":"storage/ig_storage.json",
            "WHATSAPP_STORAGE":"storage/wa_storage.json",
            "KEYWORDS":["NR01","risco psicossocial","burnout","assédio"],
            "POST_FREQUENCY_MIN": 60,
            "REPORT_HOUR":"06:00",
            "PUBLIC_URL":"https://humaniqai.example"
        }, fh, indent=2)
for f in [OUTBOX_FILE, LOG_FILE, METRICS_FILE]:
    if not os.path.exists(f):
        with open(f,'w') as fh:
            json.dump([], fh, indent=2)

def read_config():
    with open(CONFIG_FILE,'r') as fh:
        return json.load(fh)

def update_config(d):
    cfg = read_config()
    cfg.update(d)
    with open(CONFIG_FILE,'w') as fh:
        json.dump(cfg, fh, indent=2)
    log('info','Config updated: ' + ','.join(d.keys()))

def append_outbox(item):
    items = list_outbox()
    item['id'] = str(uuid.uuid4())
    item['ts'] = int(time.time())
    items.append(item)
    with open(OUTBOX_FILE,'w') as fh:
        json.dump(items, fh, indent=2)
    log('info','Outbox append: ' + item.get('title','(no title)'))
    return item['id']

def list_outbox():
    with open(OUTBOX_FILE,'r') as fh:
        return json.load(fh)

def log(level, msg):
    entry = {"ts":int(time.time()), "level":level, "msg":msg}
    logs = []
    try:
        with open(LOG_FILE,'r') as fh:
            logs = json.load(fh)
    except:
        logs = []
    logs.insert(0, entry)
    logs = logs[:500]
    with open(LOG_FILE,'w') as fh:
        json.dump(logs, fh, indent=2)

def get_logs(limit=100):
    with open(LOG_FILE,'r') as fh:
        logs = json.load(fh)
    return logs[:limit]

def metrics():
    with open(METRICS_FILE,'r') as fh:
        return json.load(fh)

def update_metrics(d):
    cur = metrics()
    cur.append({"ts":int(time.time()), **d})
    with open(METRICS_FILE,'w') as fh:
        json.dump(cur[-500:], fh, indent=2)

# ===== LISTENER FUNCTIONS =====

MONITORED_POSTS_FILE = os.path.join(BASE, 'monitored_posts.json')
COMMENT_HISTORY_FILE = os.path.join(BASE, 'comment_history.json')
BLACKLIST_FILE = os.path.join(BASE, 'blacklist.json')
LISTENER_METRICS_FILE = os.path.join(BASE, 'listener_metrics.json')

# Inicializar arquivos do listener
for f in [MONITORED_POSTS_FILE, COMMENT_HISTORY_FILE, LISTENER_METRICS_FILE]:
    if not os.path.exists(f):
        with open(f, 'w') as fh:
            json.dump([], fh, indent=2)

if not os.path.exists(BLACKLIST_FILE):
    with open(BLACKLIST_FILE, 'w') as fh:
        json.dump({"usernames": [], "keywords": []}, fh, indent=2)

def get_monitored_posts():
    """Retorna lista de posts monitorados"""
    try:
        with open(MONITORED_POSTS_FILE, 'r', encoding='utf-8') as fh:
            return json.load(fh)
    except:
        return []

def save_monitored_post(post_data):
    """Salva novo post monitorado"""
    posts = get_monitored_posts()
    posts.insert(0, post_data)
    posts = posts[:1000]  # Manter apenas últimos 1000
    with open(MONITORED_POSTS_FILE, 'w', encoding='utf-8') as fh:
        json.dump(posts, fh, indent=2, ensure_ascii=False)

def get_pending_posts():
    """Retorna posts que ainda não foram comentados"""
    posts = get_monitored_posts()
    return [p for p in posts if not p.get('commented', False)]

def mark_post_as_commented(post_id, comment_id):
    """Marca post como comentado"""
    posts = get_monitored_posts()
    for post in posts:
        if post.get('id') == post_id:
            post['commented'] = True
            post['comment_id'] = comment_id
            post['commented_at'] = time.time()
            break
    with open(MONITORED_POSTS_FILE, 'w', encoding='utf-8') as fh:
        json.dump(posts, fh, indent=2, ensure_ascii=False)

def get_comment_history():
    """Retorna histórico de comentários"""
    try:
        with open(COMMENT_HISTORY_FILE, 'r', encoding='utf-8') as fh:
            return json.load(fh)
    except:
        return []

def save_comment_history(comment_data):
    """Salva comentário no histórico"""
    comments = get_comment_history()
    comments.insert(0, comment_data)
    comments = comments[:500]  # Manter apenas últimos 500
    with open(COMMENT_HISTORY_FILE, 'w', encoding='utf-8') as fh:
        json.dump(comments, fh, indent=2, ensure_ascii=False)

def get_comments_today():
    """Retorna comentários feitos hoje"""
    from datetime import datetime, timedelta
    comments = get_comment_history()
    today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    
    today_comments = []
    for comment in comments:
        try:
            comment_time = datetime.fromisoformat(comment.get('created_at', ''))
            if comment_time >= today_start:
                today_comments.append(comment)
        except:
            continue
    
    return today_comments

def get_blacklist():
    """Retorna blacklist de concorrentes"""
    try:
        with open(BLACKLIST_FILE, 'r', encoding='utf-8') as fh:
            return json.load(fh)
    except:
        return {"usernames": [], "keywords": []}

def add_to_blacklist(username=None, keyword=None):
    """Adiciona item à blacklist"""
    blacklist = get_blacklist()
    
    if username:
        if username not in blacklist['usernames']:
            blacklist['usernames'].append(username)
            log('info', f'Added to blacklist: {username}')
    
    if keyword:
        if keyword not in blacklist['keywords']:
            blacklist['keywords'].append(keyword)
            log('info', f'Added keyword to blacklist: {keyword}')
    
    with open(BLACKLIST_FILE, 'w', encoding='utf-8') as fh:
        json.dump(blacklist, fh, indent=2, ensure_ascii=False)

def remove_from_blacklist(username=None, keyword=None):
    """Remove item da blacklist"""
    blacklist = get_blacklist()
    
    if username and username in blacklist['usernames']:
        blacklist['usernames'].remove(username)
        log('info', f'Removed from blacklist: {username}')
    
    if keyword and keyword in blacklist['keywords']:
        blacklist['keywords'].remove(keyword)
        log('info', f'Removed keyword from blacklist: {keyword}')
    
    with open(BLACKLIST_FILE, 'w', encoding='utf-8') as fh:
        json.dump(blacklist, fh, indent=2, ensure_ascii=False)

def update_listener_metrics(data):
    """Atualiza métricas do listener"""
    try:
        with open(LISTENER_METRICS_FILE, 'r', encoding='utf-8') as fh:
            metrics = json.load(fh)
    except:
        metrics = []
    
    metrics.insert(0, {"ts": int(time.time()), **data})
    metrics = metrics[:500]  # Manter apenas últimos 500
    
    with open(LISTENER_METRICS_FILE, 'w', encoding='utf-8') as fh:
        json.dump(metrics, fh, indent=2, ensure_ascii=False)

def get_listener_metrics():
    """Retorna métricas do listener"""
    try:
        with open(LISTENER_METRICS_FILE, 'r', encoding='utf-8') as fh:
            return json.load(fh)
    except:
        return []

# ===== LINKEDIN LISTENER FUNCTIONS =====

LINKEDIN_POSTS_FILE = os.path.join(BASE, 'linkedin_posts.json')
LINKEDIN_COMMENTS_FILE = os.path.join(BASE, 'linkedin_comments.json')
LINKEDIN_BLACKLIST_FILE = os.path.join(BASE, 'linkedin_blacklist.json')
LINKEDIN_METRICS_FILE = os.path.join(BASE, 'linkedin_metrics.json')

# Inicializar arquivos do LinkedIn listener
for f in [LINKEDIN_POSTS_FILE, LINKEDIN_COMMENTS_FILE, LINKEDIN_METRICS_FILE]:
    if not os.path.exists(f):
        with open(f, 'w') as fh:
            json.dump([], fh, indent=2)

if not os.path.exists(LINKEDIN_BLACKLIST_FILE):
    with open(LINKEDIN_BLACKLIST_FILE, 'w') as fh:
        json.dump({"users": [], "keywords": []}, fh, indent=2)

def get_linkedin_posts():
    """Retorna lista de posts do LinkedIn monitorados"""
    try:
        with open(LINKEDIN_POSTS_FILE, 'r', encoding='utf-8') as fh:
            return json.load(fh)
    except:
        return []

def save_linkedin_post(post_data):
    """Salva novo post do LinkedIn monitorado"""
    posts = get_linkedin_posts()
    posts.insert(0, post_data)
    posts = posts[:1000]  # Manter apenas últimos 1000
    with open(LINKEDIN_POSTS_FILE, 'w', encoding='utf-8') as fh:
        json.dump(posts, fh, indent=2, ensure_ascii=False)

def get_linkedin_pending_posts():
    """Retorna posts do LinkedIn que ainda não foram comentados"""
    posts = get_linkedin_posts()
    return [p for p in posts if not p.get('commented', False)]

def mark_linkedin_post_as_commented(post_id, comment_id):
    """Marca post do LinkedIn como comentado"""
    posts = get_linkedin_posts()
    for post in posts:
        if post.get('id') == post_id:
            post['commented'] = True
            post['comment_id'] = comment_id
            post['commented_at'] = time.time()
            break
    with open(LINKEDIN_POSTS_FILE, 'w', encoding='utf-8') as fh:
        json.dump(posts, fh, indent=2, ensure_ascii=False)

def get_linkedin_comment_history():
    """Retorna histórico de comentários do LinkedIn"""
    try:
        with open(LINKEDIN_COMMENTS_FILE, 'r', encoding='utf-8') as fh:
            return json.load(fh)
    except:
        return []

def save_linkedin_comment(comment_data):
    """Salva comentário do LinkedIn no histórico"""
    comments = get_linkedin_comment_history()
    comments.insert(0, comment_data)
    comments = comments[:500]  # Manter apenas últimos 500
    with open(LINKEDIN_COMMENTS_FILE, 'w', encoding='utf-8') as fh:
        json.dump(comments, fh, indent=2, ensure_ascii=False)

def get_linkedin_comments_today():
    """Retorna comentários do LinkedIn feitos hoje"""
    from datetime import datetime, timedelta
    comments = get_linkedin_comment_history()
    today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    
    today_comments = []
    for comment in comments:
        try:
            comment_time = datetime.fromisoformat(comment.get('created_at', ''))
            if comment_time >= today_start:
                today_comments.append(comment)
        except:
            continue
    
    return today_comments

def get_linkedin_blacklist():
    """Retorna blacklist de concorrentes do LinkedIn"""
    try:
        with open(LINKEDIN_BLACKLIST_FILE, 'r', encoding='utf-8') as fh:
            return json.load(fh)
    except:
        return {"users": [], "keywords": []}

def add_to_linkedin_blacklist(user=None, keyword=None):
    """Adiciona item à blacklist do LinkedIn"""
    blacklist = get_linkedin_blacklist()
    
    if user:
        if user not in blacklist['users']:
            blacklist['users'].append(user)
            log('info', f'Added to LinkedIn blacklist: {user}')
    
    if keyword:
        if keyword not in blacklist['keywords']:
            blacklist['keywords'].append(keyword)
            log('info', f'Added keyword to LinkedIn blacklist: {keyword}')
    
    with open(LINKEDIN_BLACKLIST_FILE, 'w', encoding='utf-8') as fh:
        json.dump(blacklist, fh, indent=2, ensure_ascii=False)

def remove_from_linkedin_blacklist(user=None, keyword=None):
    """Remove item da blacklist do LinkedIn"""
    blacklist = get_linkedin_blacklist()
    
    if user and user in blacklist['users']:
        blacklist['users'].remove(user)
        log('info', f'Removed from LinkedIn blacklist: {user}')
    
    if keyword and keyword in blacklist['keywords']:
        blacklist['keywords'].remove(keyword)
        log('info', f'Removed keyword from LinkedIn blacklist: {keyword}')
    
    with open(LINKEDIN_BLACKLIST_FILE, 'w', encoding='utf-8') as fh:
        json.dump(blacklist, fh, indent=2, ensure_ascii=False)

def update_linkedin_metrics(data):
    """Atualiza métricas do LinkedIn listener"""
    try:
        with open(LINKEDIN_METRICS_FILE, 'r', encoding='utf-8') as fh:
            metrics = json.load(fh)
    except:
        metrics = []
    
    metrics.insert(0, {"ts": int(time.time()), **data})
    metrics = metrics[:500]  # Manter apenas últimos 500
    
    with open(LINKEDIN_METRICS_FILE, 'w', encoding='utf-8') as fh:
        json.dump(metrics, fh, indent=2, ensure_ascii=False)

def get_linkedin_metrics():
    """Retorna métricas do LinkedIn listener"""
    try:
        with open(LINKEDIN_METRICS_FILE, 'r', encoding='utf-8') as fh:
            return json.load(fh)
    except:
        return []
