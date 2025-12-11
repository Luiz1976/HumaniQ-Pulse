import os, time
from modules import db, reports
try:
    from playwright.sync_api import sync_playwright
except Exception as e:
    db.log('warn','Playwright import failed: '+str(e))
    sync_playwright = None

def send_report(to_number):
    cfg = db.read_config()
    storage_file = cfg.get('WHATSAPP_STORAGE','storage/wa_storage.json')
    pdf = reports.generate_daily_pdf()
    if sync_playwright is None:
        db.log('warn','Playwright missing; saved PDF at '+pdf)
        return False, 'playwright-missing'
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False)
            context = browser.new_context(storage_state=storage_file)
            page = context.new_page()
            page.goto("https://web.whatsapp.com/")
            time.sleep(5)
            search = page.query_selector("div[contenteditable='true']")
            if search:
                search.click()
                page.keyboard.type(to_number)
                time.sleep(2)
                page.keyboard.press('Enter')
                time.sleep(2)
                attach = page.query_selector("span[data-icon='clip']")
                if attach:
                    attach.click(); time.sleep(1)
                    file_input = page.query_selector("input[type='file']")
                    if file_input:
                        file_input.set_input_files(pdf)
                        time.sleep(2)
                        send_btn = page.query_selector("span[data-icon='send']")
                        if send_btn:
                            send_btn.click(); time.sleep(1)
            context.close(); browser.close()
            db.update_metrics({'event':'wa_sent','status':'ok'})
            db.log('info','WhatsApp report sent to '+to_number)
            return True, 'sent'
    except Exception as e:
        db.log('error','WA send error: '+str(e))
        return False, str(e)
