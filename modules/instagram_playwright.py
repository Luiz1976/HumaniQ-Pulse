import os, time
from modules import db
try:
    from playwright.sync_api import sync_playwright
except Exception as e:
    db.log('warn','Playwright import failed: '+str(e))
    sync_playwright = None

def interactive_login():
    """Capture Instagram session from user's browser"""
    if sync_playwright is None:
        return False
    
    try:
        with sync_playwright() as p:
            # Launch browser with user data to access existing sessions
            browser = p.chromium.launch(
                headless=False,
                args=['--disable-blink-features=AutomationControlled']
            )
            context = browser.new_context()
            page = context.new_page()
            
            # Go directly to LOGIN page (not signup)
            page.goto('https://www.instagram.com/accounts/login/')
            
            db.log('info', 'Aguardando login no Instagram...')
            
            # Wait a bit for page to load
            time.sleep(3)
            
            # Wait up to 5 minutes for login
            for i in range(60):  # 60 * 5 seconds = 5 minutes
                time.sleep(5)
                
                try:
                    current_url = page.url
                    
                    # Check if we're no longer on login/signup pages
                    if not any(x in current_url for x in ['/accounts/login', '/accounts/emailsignup', '/accounts/signup']):
                        # Also check for logged-in elements
                        try:
                            # Robust verification of logged in state
                            if page.url == 'https://www.instagram.com/' or '/direct/inbox' in page.url:
                                return True
                            
                            # Check for common elements
                            if page.locator('svg[aria-label="Home"]').count() > 0:
                                return True
                            if page.locator('svg[aria-label="Search"]').count() > 0:
                                return True
                            if page.locator('img[alt*="profile"]').count() > 0:
                                return True
                            
                            # User is logged in, save the session
                            storage_file = os.path.join('storage', 'ig_storage.json')
                            context.storage_state(path=storage_file)
                            browser.close()
                            db.log('info', 'Sessão do Instagram salva com sucesso!')
                            return True
                        except:
                            pass
                    
                    # Log progress every 30 seconds
                    if i % 6 == 0:
                        db.log('info', f'Aguardando login... ({i*5}s)')
                        
                except Exception as e:
                    db.log('warn', f'Erro durante verificação: {str(e)}')
                    continue
            
            # Timeout
            browser.close()
            db.log('warn', 'Tempo esgotado para login no Instagram')
            return False
            
    except Exception as e:
        db.log('error', f'Erro ao capturar sessão do Instagram: {str(e)}')
        return False

def perform_login(username, password):
    """Perform automated Instagram login and save session"""
    if sync_playwright is None:
        return False
    
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False)
            context = browser.new_context()
            page = context.new_page()
            
            # Navigate to Instagram login
            page.goto('https://www.instagram.com/accounts/login/')
            time.sleep(3)
            
            # Fill in credentials
            page.fill('input[name="username"]', username)
            page.fill('input[name="password"]', password)
            
            # Click login button
            page.click('button[type="submit"]')
            time.sleep(5)
            
            # Check login result
            try:
                # Wait for navigation away from login page
                page.wait_for_url(lambda u: 'accounts/login' not in u, timeout=10000)
            except:
                pass
            
            # Check for common post-login modals
            try:
                if page.get_by_text("Save your login info?").is_visible():
                     page.get_by_text("Not Now").click()
                if page.get_by_text("Turn on Notifications").is_visible():
                     page.get_by_text("Not Now").click()
            except:
                pass

            # Final verification
            if 'accounts/login' in page.url or page.locator('.error-alert').is_visible():
                db.log('error', f'Instagram login failed. URL: {page.url}')
                browser.close()
                return False
            
            # Save session
            storage_file = os.path.join('storage', 'ig_storage.json')
            context.storage_state(path=storage_file)
            
            browser.close()
            db.log('info', f'Instagram login successful for {username}')
            return True
            
    except Exception as e:
        db.log('error', f'Instagram login error: {str(e)}')
        return False

def post(item):
    cfg = db.read_config()
    auto = cfg.get('AUTOMATIC_POSTING', False)
    storage_file = cfg.get('INSTAGRAM_STORAGE','storage/ig_storage.json')
    if not auto or sync_playwright is None:
        db.append_outbox(item)
        db.update_metrics({'event':'ig_saved','status':'simulate'})
        return False, 'simulate'
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(storage_state=storage_file)
            page = context.new_page()
            page.goto("https://www.instagram.com/")
            time.sleep(2)
            # Quick login check (UI may vary)
            if page.query_selector("svg[aria-label='Home']") is None and page.query_selector("img[alt*='profile']") is None:
                db.log('error','Instagram session invalid.')
                db.append_outbox(item)
                return False, 'session-invalid'
            # Attempt create post flow (Instagram web UI changes often: this is best-effort)
            page.goto("https://www.instagram.com/create/select/")
            time.sleep(2)
            upload_input = page.query_selector("input[type='file']")
            if upload_input is None:
                db.log('error','Upload input not found; UI mismatch.')
                db.append_outbox(item)
                return False, 'no-upload-input'
            img_path = item.get('image')
            if img_path.endswith('.svg'):
                # render svg to png via a temporary page
                tmp = context.new_page()
                tmp.set_viewport_size({"width":1080,"height":1080})
                tmp.goto("file://" + os.path.abspath(img_path))
                time.sleep(1)
                png = img_path.replace('.svg','.png')
                tmp.screenshot(path=png)
                tmp.close()
                upload_input.set_input_files(png)
            else:
                upload_input.set_input_files(img_path)
            time.sleep(2)
            # click next buttons and publish (may need selector tuning)
            buttons = page.query_selector_all("button")
            for b in buttons:
                try:
                    text = b.inner_text().strip().lower()
                except:
                    text = ""
                if 'next' in text or 'avançar' in text:
                    b.click(); time.sleep(1)
            for b in buttons:
                try:
                    text = b.inner_text().strip().lower()
                except:
                    text = ""
                if 'share' in text or 'publicar' in text or 'compartilhar' in text:
                    b.click(); time.sleep(2); break
            context.close(); browser.close()
            db.update_metrics({'event':'ig_post','status':'ok'})
            db.log('info','Instagram post flow attempted.')
            return True, 'posted'
    except Exception as e:
        db.log('error','IG post error: '+str(e))
        db.append_outbox(item)
        return False, str(e)
