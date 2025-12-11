import threading, time, traceback, random
from . import generator, db, poster, reports

_running = {"last_run": None, "posts":0, "running":True, "listener_last_scan": None, "listener_last_comment": None}

def get_status():
    cfg = db.read_config()
    return {
        "running": _running["running"], 
        "last_run": _running["last_run"], 
        "posts": _running["posts"], 
        "listener_last_scan": _running.get("listener_last_scan"),
        "listener_last_comment": _running.get("listener_last_comment"),
        "config": cfg
    }

def run_listener_scan():
    """Executa scan do listener"""
    try:
        from . import instagram_listener
        listener = instagram_listener.get_listener()
        
        if listener.config.get('enabled', False):
            db.log('info', 'Running scheduled listener scan')
            listener.scan_recent_posts()
            _running['listener_last_scan'] = int(time.time())
    except Exception as e:
        db.log('error', f'Listener scan error: {str(e)}')
        traceback.print_exc()

def run_listener_comments():
    """Processa fila de comentários"""
    try:
        from . import instagram_listener
        listener = instagram_listener.get_listener()
        
        if listener.config.get('enabled', False):
            db.log('info', 'Processing listener comment queue')
            listener.process_comment_queue()
            _running['listener_last_comment'] = int(time.time())
    except Exception as e:
        db.log('error', f'Listener comment error: {str(e)}')
        traceback.print_exc()

def run_listener_retroactive():
    """Executa varredura retroativa incremental"""
    try:
        from . import instagram_listener
        listener = instagram_listener.get_listener()
        
        if listener.config.get('enabled', False):
            db.log('info', 'Running retroactive scan')
            listener.scan_retroactive_incremental()
    except Exception as e:
        db.log('error', f'Listener retroactive error: {str(e)}')
        traceback.print_exc()

# ===== LINKEDIN LISTENER FUNCTIONS =====

def run_linkedin_scan():
    """Executa scan de posts do LinkedIn (executado em thread)"""
    try:
        from modules import linkedin_listener
        listener = linkedin_listener.get_listener()
        
        if listener.config.get('enabled', False):
            db.log('info', 'Running LinkedIn posts scan')
            listener.scan_recent_posts()
    except Exception as e:
        db.log('error', f'LinkedIn scan error: {str(e)}')
        traceback.print_exc()

def run_linkedin_comments():
    """Processa fila de comentários do LinkedIn (executado em thread)"""
    try:
        from modules import linkedin_listener
        listener = linkedin_listener.get_listener()
        
        if listener.config.get('enabled', False):
            db.log('info', 'Processing LinkedIn comment queue')
            listener.process_comment_queue()
    except Exception as e:
        db.log('error', f'LinkedIn comments error: {str(e)}')
        traceback.print_exc()

def start_scheduler():
    db.log('info','Scheduler starting (zero-cost autonomous + listener).')
    
    # Contadores para tarefas periódicas
    minutes_elapsed = 0
    
    try:
        while True:
            try:
                cfg = db.read_config()
                
                # Tarefa principal: gerar e postar conteúdo
                item = generator.generate_content()
                ok, info = poster.publish(item)
                if not ok:
                    db.append_outbox(item)
                _running['last_run'] = int(time.time())
                _running['posts'] += 1
                db.log('info', f'Generated: {item["title"]} (result: {info})')
                
                # Daily report trigger
                report_hour = cfg.get('REPORT_HOUR','06:00')
                hr = time.strftime('%H:%M')
                if hr == report_hour:
                    to = cfg.get('REPORT_TO','')
                    if to:
                        poster.send_daily_report(to)
                
                # Tarefas do listener (executar em intervalos específicos)
                # A cada 15 minutos: scan de posts
                if minutes_elapsed % 15 == 0:
                    threading.Thread(target=run_listener_scan, daemon=True).start()
                
                # A cada 30 minutos: processar comentários
                if minutes_elapsed % 30 == 0:
                    threading.Thread(target=run_listener_comments, daemon=True).start()
                
                # A cada 6 horas (360 minutos): varredura retroativa
                if minutes_elapsed % 360 == 0:
                    threading.Thread(target=run_listener_retroactive, daemon=True).start()
                
                # ===== LINKEDIN LISTENER TASKS =====
                # A cada 10 minutos: scan LinkedIn
                if minutes_elapsed % 10 == 0:
                    threading.Thread(target=run_linkedin_scan, daemon=True).start()
                
                # A cada 30 minutos: processar comentários LinkedIn
                if minutes_elapsed % 30 == 0:
                    threading.Thread(target=run_linkedin_comments, daemon=True).start()
                
                # Aguardar intervalo configurado
                interval = int(cfg.get('POST_FREQUENCY_MIN', 60))
                sleep_seconds = interval*60 + random.randint(5,60)
                
                # Incrementar contador (aproximado)
                minutes_elapsed += interval
                
                time.sleep(sleep_seconds)
                
            except Exception as e:
                db.log('error','Scheduler inner error: ' + str(e))
                traceback.print_exc()
                time.sleep(30)
    except Exception as e:
        db.log('error','Scheduler stopped: ' + str(e))

