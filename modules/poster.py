from . import db, instagram_api, whatsapp_playwright
def publish(item):
    cfg = db.read_config()
    if cfg.get('AUTOMATIC_POSTING', False):
        return instagram_api.post(item)
    else:
        db.append_outbox(item)
        return False, 'simulate'

def send_daily_report(to_number):
    return whatsapp_playwright.send_report(to_number)
