import random, os, time, shutil
from . import db

def generate_content():
    cfg = db.read_config()
    
    # PNL & Copywriting Templates (Pain -> Agitation -> Solution -> Action)
    templates = [
        {
            "hook": "Você já sentiu que sua equipe está à beira de um colapso silencioso?",
            "body": "A Nova NR01 não é apenas burocracia. É o mapa para identificar os riscos invisíveis que drenam a produtividade e a saúde mental dos seus colaboradores. Ignorar isso custa caro.",
            "solution": "A HumaniQ transforma conformidade em cultura de bem-estar com IA.",
            "cta": "Descubra como blindar sua empresa agora: www.humaniqai.com.br"
        },
        {
            "hook": "Imagine visualizar a saúde mental da sua empresa em tempo real.",
            "body": "Sem dados, você está pilotando no escuro. O Burnout e o Assédio são fantasmas que assombram os resultados. Mas e se você pudesse prever e prevenir?",
            "solution": "Nosso mapeamento psicossocial online atende 100% da Nova NR01 e entrega insights de ouro.",
            "cta": "Faça o teste grátis ou agende uma demo: www.humaniqai.com.br"
        },
        {
            "hook": "O passivo trabalhista que você não vê é o que mais assusta.",
            "body": "Riscos psicossociais são a nova fronteira da segurança do trabalho. Auditorias estão chegando. Sua empresa está pronta ou exposta?",
            "solution": "Automatize seu PGR e proteja seu maior ativo: as pessoas.",
            "cta": "Adequação imediata e simples aqui: www.humaniqai.com.br"
        },
        {
            "hook": "O Segredo dos RHs de Alta Performance revelado.",
            "body": "Eles não 'acham', eles sabem. Com a IA da HumaniQ, você monitora o clima, identifica riscos e age antes do problema explodir.",
            "solution": "Tecnologia de ponta para cuidar de gente de verdade.",
            "cta": "Veja a revolução acontecer na sua tela: www.humaniqai.com.br"
        },
        {
            "hook": "Sua empresa passaria em uma auditoria de riscos psicossociais hoje?",
            "body": "A dúvida é o primeiro sinal de perigo. Não espere a notificação chegar para agir. A prevenção é 10x mais barata que a correção.",
            "solution": "Relatórios automáticos, sigilo garantido e conformidade total com a NR01.",
            "cta": "Faça um diagnóstico expresso agora: www.humaniqai.com.br"
        },
        {
            "hook": "Pare de apagar incêndios emocionais na sua equipe.",
            "body": "Burnout não acontece da noite para o dia. Ele deixa rastros. Nossa IA detecta esses sinais fracos antes que virem estatística de afastamento.",
            "solution": "Gestão baseada em dados, não em palpites.",
            "cta": "Comece a monitorar gratuitamente: www.humaniqai.com.br"
        }
    ]
    
    selected_template = random.choice(templates)
    title = selected_template["hook"]
    text = f"{selected_template['hook']}\n\n{selected_template['body']}\n\n🚀 {selected_template['solution']}\n\n👉 {selected_template['cta']}\n\n#NR01 #SaudeMental #RH #SegurancaDoTrabalho #HumaniQ"
    
    posts_dir = os.path.join(os.path.dirname(__file__),'..','storage','posts')
    os.makedirs(posts_dir, exist_ok=True)
    
    # Use ONLY the specific promo images
    assets_dir = os.path.join(os.path.dirname(__file__),'..','assets')
    promo_images = [
        os.path.join(assets_dir, 'promo_1.png'),
        os.path.join(assets_dir, 'promo_2.png')
    ]
    
    # Check if assets exist
    available_images = [img for img in promo_images if os.path.exists(img)]
    
    if available_images:
        # Pick one of the two promo images
        source_image = random.choice(available_images)
        filename = os.path.join(posts_dir, f"post_{int(time.time())}.png")
        try:
            shutil.copy2(source_image, filename)
        except Exception as e:
            db.log('error', f'Error copying image: {e}')
            # Fallback to creating a simple image if copy fails
            _create_placeholder(filename, title)
    else:
        db.log('error', 'Promo images not found in assets folder!')
        # Fallback
        filename = os.path.join(posts_dir, f"post_{int(time.time())}.png")
        _create_placeholder(filename, title)
    
    return {"title": title, "text": text, "image": filename, "source":"auto_pnl"}

def _create_placeholder(filename, title):
    try:
        from PIL import Image, ImageDraw, ImageFont
        img = Image.new('RGB', (1080, 1080), color='#0b1220')
        draw = ImageDraw.Draw(img)
        try:
            font_large = ImageFont.truetype("arial.ttf", 48)
        except:
            font_large = ImageFont.load_default()
        draw.text((540, 540), "HumaniQ Promo\nCheck Assets", fill='white', font=font_large, anchor='mm')
        img.save(filename, 'PNG')
    except:
        with open(filename, 'wb') as fh:
            fh.write(b'PNG placeholder')
