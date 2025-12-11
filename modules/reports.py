import os, time
from modules import db
try:
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas
except Exception as e:
    db.log('warn','reportlab not available: '+str(e))
    canvas = None

def generate_daily_pdf():
    storage = os.path.join(os.path.dirname(__file__),'..','storage')
    path = os.path.join(storage, f"report_{int(time.time())}.pdf")
    try:
        c = canvas.Canvas(path, pagesize=A4)
        c.setFont("Helvetica", 12)
        c.drawString(40, 800, "HumaniQ Pulse - Relatório Diário")
        c.drawString(40, 780, f"Timestamp: {int(time.time())}")
        c.drawString(40, 760, "Métricas geradas automaticamente.")
        c.showPage(); c.save()
        return path
    except Exception:
        with open(path,'wb') as fh:
            fh.write(b"PDF placeholder\n")
        return path
