#!/usr/bin/env python3
"""
Gerador de Comentários com PNL e Técnicas de Conversão
Utiliza rapport, ancoragem e storytelling para engajamento
"""
import random
import re
from datetime import datetime

class CommentGenerator:
    """Gera comentários personalizados usando técnicas de PNL"""
    
    def __init__(self):
        self.landing_page = "www.humaniqai.com.br"
        
        # Templates com técnicas de PNL
        self.templates = [
            # Template 1: Empático + Solução
            {
                "id": "empatico_solucao",
                "text": "Entendo perfeitamente {mirror_concern}. A nova NR01 realmente trouxe desafios, mas também oportunidades! A HumaniQ AI desenvolveu uma solução 100% online que simplifica todo o processo de mapeamento. Dá uma olhada: {link} 🚀",
                "triggers": ["dúvida", "dificuldade", "desafio", "problema", "ajuda", "como"]
            },
            # Template 2: Educativo + Autoridade
            {
                "id": "educativo_autoridade",
                "text": "Ótima discussão sobre {topic}! Para quem está buscando conformidade com a NR01, vale conhecer ferramentas que automatizam o mapeamento de riscos psicossociais. A HumaniQ AI é uma delas e é totalmente digital. Confira: {link} 💡",
                "triggers": ["discussão", "debate", "opinião", "pensar", "acredito"]
            },
            # Template 3: Colaborativo + Valor
            {
                "id": "colaborativo_valor",
                "text": "Que legal ver empresas se preocupando com isso! Se precisar de ajuda com o mapeamento de riscos psicossociais, a HumaniQ AI oferece uma plataforma completa e intuitiva. Vale a pena conhecer: {link} ✨",
                "triggers": ["preocupação", "cuidado", "importante", "essencial", "necessário"]
            },
            # Template 4: Validação + CTA Suave
            {
                "id": "validacao_cta",
                "text": "Você está no caminho certo! {validation} A HumaniQ AI pode acelerar esse processo com mapeamento 100% online e conforme a NR01. Veja como: {link} ⚡",
                "triggers": ["tentando", "buscando", "procurando", "querendo", "precisando"]
            },
            # Template 5: Storytelling Micro
            {
                "id": "storytelling",
                "text": "Muitas empresas estavam na mesma situação até descobrirem a HumaniQ AI. Nossa plataforma automatiza todo o mapeamento de riscos psicossociais e gera relatórios prontos. Rapidez + Conformidade NR01: {link} 🎯",
                "triggers": ["tempo", "rápido", "urgente", "prazo", "demora"]
            },
            # Template 6: Pergunta Reflexiva + Solução
            {
                "id": "reflexivo_solucao",
                "text": "Já pensou em automatizar esse processo? A HumaniQ AI oferece mapeamento de riscos psicossociais 100% digital, com IA ativa e conforme a nova NR01. Vale conferir: {link} 🤖",
                "triggers": ["manual", "planilha", "excel", "papel", "documento"]
            },
            # Template 7: Urgência + Benefício
            {
                "id": "urgencia_beneficio",
                "text": "A NR01 já está em vigor e a conformidade é obrigatória! A HumaniQ AI simplifica todo o processo com uma solução digital completa. Economize tempo e evite multas: {link} ⏰",
                "triggers": ["prazo", "multa", "fiscalização", "auditoria", "urgente"]
            },
            # Template 8: Social Proof + Convite
            {
                "id": "social_proof",
                "text": "Várias empresas já estão usando a HumaniQ AI para se adequar à NR01 de forma rápida e eficiente. Mapeamento de riscos psicossociais 100% online. Conheça: {link} 👥",
                "triggers": ["outros", "empresas", "mercado", "concorrência", "todos"]
            },
            # Template 9: Técnico + Prático
            {
                "id": "tecnico_pratico",
                "text": "Para atender a NR01, o mapeamento de riscos psicossociais precisa ser robusto e documentado. A HumaniQ AI oferece isso com tecnologia de IA e interface intuitiva. Veja: {link} 📊",
                "triggers": ["técnico", "metodologia", "processo", "sistema", "ferramenta"]
            },
            # Template 10: Direto + Benefício Claro
            {
                "id": "direto_beneficio",
                "text": "HumaniQ AI: Mapeamento de Riscos Psicossociais 100% Online, conforme NR01. Rápido, Digital e Conforme. Acesse: {link} ✅",
                "triggers": ["solução", "plataforma", "sistema", "software", "app"]
            }
        ]
        
        # Variações para espelhamento
        self.mirror_phrases = {
            "dúvida": "sua dúvida sobre riscos psicossociais",
            "dificuldade": "a dificuldade com a implementação da NR01",
            "desafio": "esse desafio da nova NR01",
            "problema": "o problema que você está enfrentando",
            "ajuda": "sua necessidade de ajuda com a NR01",
            "como": "sua questão sobre como implementar"
        }
        
        self.validation_phrases = [
            "A preocupação com a saúde mental dos colaboradores é fundamental",
            "Investir em riscos psicossociais é investir em produtividade",
            "A conformidade com a NR01 protege tanto a empresa quanto os colaboradores",
            "Essa é uma decisão estratégica importante",
            "A gestão de riscos psicossociais é o futuro do RH"
        ]
        
        self.topic_variations = [
            "riscos psicossociais",
            "a nova NR01",
            "saúde mental no trabalho",
            "bem-estar dos colaboradores",
            "segurança do trabalho"
        ]
    
    def generate(self, post_context, keywords_found):
        """
        Gera comentário personalizado baseado no contexto do post
        
        Args:
            post_context: dict com 'caption', 'username', etc.
            keywords_found: list de palavras-chave encontradas
            
        Returns:
            dict com 'text', 'template_id', 'personalization'
        """
        caption = post_context.get('caption', '').lower()
        
        # Selecionar template baseado em triggers
        selected_template = self._select_template(caption)
        
        # Personalizar template
        comment_text = self._personalize_template(selected_template, caption, keywords_found)
        
        # Adicionar variação natural
        comment_text = self._add_natural_variation(comment_text)
        
        return {
            'text': comment_text,
            'template_id': selected_template['id'],
            'personalization': {
                'keywords_found': keywords_found,
                'triggers_matched': self._find_triggers(caption, selected_template)
            }
        }
    
    def _select_template(self, caption):
        """Seleciona template baseado em triggers encontrados no texto"""
        matching_templates = []
        
        for template in self.templates:
            triggers = template.get('triggers', [])
            for trigger in triggers:
                if trigger in caption:
                    matching_templates.append(template)
                    break
        
        # Se encontrou templates com triggers, escolhe um aleatório
        if matching_templates:
            return random.choice(matching_templates)
        
        # Caso contrário, escolhe template genérico
        return random.choice(self.templates)
    
    def _personalize_template(self, template, caption, keywords_found):
        """Personaliza template com espelhamento e contexto"""
        text = template['text']
        
        # Substituir {link}
        text = text.replace('{link}', self.landing_page)
        
        # Substituir {topic}
        if '{topic}' in text:
            topic = random.choice(self.topic_variations)
            text = text.replace('{topic}', topic)
        
        # Substituir {mirror_concern} com espelhamento
        if '{mirror_concern}' in text:
            mirror = self._extract_mirror(caption)
            text = text.replace('{mirror_concern}', mirror)
        
        # Substituir {validation}
        if '{validation}' in text:
            validation = random.choice(self.validation_phrases)
            text = text.replace('{validation}', validation)
        
        return text
    
    def _extract_mirror(self, caption):
        """Extrai frase para espelhamento do caption"""
        for key, phrase in self.mirror_phrases.items():
            if key in caption:
                return phrase
        
        # Fallback genérico
        return "sua preocupação com a NR01"
    
    def _find_triggers(self, caption, template):
        """Encontra triggers que matcharam"""
        triggers = template.get('triggers', [])
        found = [t for t in triggers if t in caption]
        return found
    
    def _add_natural_variation(self, text):
        """Adiciona pequenas variações para parecer mais natural"""
        variations = {
            '!': ['!', '! 😊', '! 👍'],
            'Dá uma olhada': ['Dá uma olhada', 'Confira', 'Veja aqui', 'Dá uma conferida'],
            'Vale a pena': ['Vale a pena', 'Vale muito a pena', 'Recomendo'],
            'Confira': ['Confira', 'Veja', 'Dá uma olhada', 'Acesse'],
            'Veja como': ['Veja como', 'Descubra como', 'Saiba mais'],
        }
        
        for original, options in variations.items():
            if original in text:
                text = text.replace(original, random.choice(options), 1)
        
        return text
    
    def generate_batch(self, posts, max_comments=10):
        """
        Gera comentários para múltiplos posts
        Garante variação entre comentários
        
        Args:
            posts: lista de dicts com contexto dos posts
            max_comments: número máximo de comentários a gerar
            
        Returns:
            lista de dicts com comentários gerados
        """
        comments = []
        used_templates = []
        
        for post in posts[:max_comments]:
            # Evitar usar o mesmo template consecutivamente
            attempts = 0
            while attempts < 5:
                comment = self.generate(post, post.get('keywords_found', []))
                
                # Se não usou esse template recentemente, aceita
                if comment['template_id'] not in used_templates[-3:]:
                    comments.append({
                        'post_id': post.get('id'),
                        'comment': comment
                    })
                    used_templates.append(comment['template_id'])
                    break
                
                attempts += 1
            
            # Se não conseguiu variação, aceita mesmo assim
            if attempts == 5:
                comments.append({
                    'post_id': post.get('id'),
                    'comment': comment
                })
        
        return comments
    
    def validate_comment(self, comment_text):
        """
        Valida se comentário está adequado
        
        Returns:
            (bool, str) - (is_valid, reason)
        """
        # Verificar tamanho
        if len(comment_text) < 20:
            return False, "Comentário muito curto"
        
        if len(comment_text) > 500:
            return False, "Comentário muito longo"
        
        # Verificar se tem link
        if self.landing_page not in comment_text:
            return False, "Comentário sem link da landing page"
        
        # Verificar se não é spam óbvio (muito repetitivo)
        words = comment_text.split()
        if len(set(words)) < len(words) * 0.5:
            return False, "Comentário muito repetitivo"
        
        return True, "OK"


# Função helper para uso rápido
def generate_comment(post_context, keywords_found):
    """Helper function para gerar comentário rapidamente"""
    generator = CommentGenerator()
    return generator.generate(post_context, keywords_found)


if __name__ == "__main__":
    # Teste do gerador
    generator = CommentGenerator()
    
    test_posts = [
        {
            'id': '1',
            'caption': 'Estou com dúvida sobre como implementar a nova NR01 na minha empresa',
            'keywords_found': ['nova NR01']
        },
        {
            'id': '2',
            'caption': 'Alguém já fez mapeamento de riscos psicossociais? É muito difícil?',
            'keywords_found': ['riscos psicossociais']
        },
        {
            'id': '3',
            'caption': 'Discussão importante sobre saúde mental no trabalho e a NR01',
            'keywords_found': ['NR01', 'riscos psicossociais']
        }
    ]
    
    print("=== Teste do Gerador de Comentários ===\n")
    
    for post in test_posts:
        comment = generator.generate(post, post['keywords_found'])
        print(f"Post: {post['caption'][:50]}...")
        print(f"Template: {comment['template_id']}")
        print(f"Comentário: {comment['text']}")
        print(f"Triggers: {comment['personalization']['triggers_matched']}")
        print("-" * 80)
        print()
