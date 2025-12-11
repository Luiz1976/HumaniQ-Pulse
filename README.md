HumaniQ Pulse — Zero-Cost Autonomous + Instagram Listener
-------------------------------------------------------------

This package automates Instagram posting AND active listening using the free `instagrapi` library and runs locally (no paid APIs required).

## NEW: Instagram Active Listening 🎯

Automatically monitors Instagram for mentions of "nova NR01" and "riscos psicossociais", then posts intelligent comments using NLP techniques to drive traffic to your landing page.

**Features:**
- ✅ Real-time monitoring of relevant hashtags
- ✅ Retroactive scanning (configurable days)
- ✅ Intelligent comment generation with 10+ templates
- ✅ NLP techniques: mirroring, rapport, storytelling
- ✅ Competitor blacklist
- ✅ Rate limiting to avoid Instagram blocks
- ✅ Full web interface for control and monitoring

Setup:
1. Create Python venv and install:
   python -m venv venv
   venv\Scripts\activate  (Windows)
   # or: source venv/bin/activate  (Linux/Mac)
   pip install -r requirements.txt

2. Run the app:
   python app.py
   Open http://localhost:8000 to access the control panel.

3. Connect to Instagram:
   - Click "Conectar Instagram" button in the web interface
   - Enter your Instagram username and password
   - The session is saved locally and reused automatically

4. Activate Listener:
   - In the "Escuta Ativa Instagram" section, click the toggle button
   - Configure keywords, hashtags, and rate limits
   - Monitor posts found and comments made in real-time

Notes:
- One-time login is required to save your Instagram session.
- Keep your machine running 24/7 for continuous autonomous operation.
- Use official HumaniQ accounts, post responsibly and respect platform terms.
- Your credentials are stored locally in encrypted session files.
- Start with conservative limits (5-10 comments/day) to avoid Instagram blocks.
- Monitor logs regularly to ensure smooth operation.

## Listener Configuration

**Default Settings:**
- Delay between comments: 30 minutes
- Max comments per day: 10
- Posts per search: 20
- Retroactive scan: 14 days

**Monitored Hashtags:**
#NR01, #novaNR01, #riscospsicossociais, #saudemental, #SST, #segurancadotrabalho, #RH, #climaorganizacional

**Keywords:**
"nova nr01", "riscos psicossociais", "saúde mental trabalho"

Adjust these in the web interface under "Configurações".

