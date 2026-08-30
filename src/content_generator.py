#!/usr/bin/env python3
"""
Gerador de Conteúdo Educacional
Integra Ollama, gTTS, Pexels e SVG Animation Engine
"""

import os
import re
import io
import base64
import ollama
import requests
from gtts import gTTS
from dotenv import load_dotenv

load_dotenv()

MODEL_NAME = os.getenv('MODEL_NAME', 'mistral:latest')
PEXELS_API_KEY = os.getenv('PEXELS_API_KEY', '')


def gerar_explicacao_ia(pergunta):
    """
    Gera explicação usando Ollama (LLM local)
    Retorna 1 parágrafo com 2-3 frases simples (SEM "Resposta X:")
    """
    prompt = f"""Você é um professor de educação básica.
    
Pergunta: {pergunta}

Gere UMA resposta com exatamente 2-3 frases simples e diretas, adequadas para estudantes.
NÃO inclua "Resposta 1:", "Resposta 2:" ou numerações.
NÃO repita a pergunta.
Vá direto ao ponto."""
    
    try:
        response = ollama.generate(
            model=MODEL_NAME,
            prompt=prompt,
            stream=False,
            temperature=0.3  # Mais determinístico, menos variação
        )
        texto = response['response'].strip()
        
        # Limpar múltiplas respostas se o modelo não obedecer
        if 'Resposta' in texto:
            texto = texto.split('Resposta')[0].strip()
        
        # Remover numerações de linhas (1:, 2:, 3:, etc)
        linhas = texto.split('\n')
        linhas_limpas = [l.strip() for l in linhas if l.strip() and not l.strip()[0].isdigit()]
        texto = ' '.join(linhas_limpas)
        
        print(f"[IA] Explicação gerada ({len(texto)} caracteres)")
        return texto
    except Exception as e:
        print(f"[ERRO] Ollama: {e}")
        return "Desculpe, não foi possível gerar a explicação neste momento."


def gerar_audio_tts(texto):
    """
    Gera áudio em português usando gTTS
    Retorna string base64 com áudio MP3
    """
    try:
        tts = gTTS(text=texto, lang='pt', slow=False)
        audio_bytes = io.BytesIO()
        tts.write_to_fp(audio_bytes)
        audio_bytes.seek(0)
        
        audio_b64 = base64.b64encode(audio_bytes.read()).decode('utf-8')
        print(f"[TTS] Áudio gerado (português)")
        return audio_b64
    except Exception as e:
        print(f"[ERRO] TTS: {e}")
        return None


def buscar_imagem_pexels(palavras_chave):
    """
    Busca imagem relevante na API do Pexels
    Retorna URL em base64 ou None
    """
    if not PEXELS_API_KEY:
        print(f"[PEXELS] API key não configurada")
        return None
    
    try:
        headers = {'Authorization': PEXELS_API_KEY}
        url = 'https://api.pexels.com/v1/search'
        params = {'query': palavras_chave, 'per_page': 1}
        
        response = requests.get(url, headers=headers, params=params, timeout=10)
        if response.status_code == 200:
            dados = response.json()
            if dados['photos']:
                foto = dados['photos'][0]
                img_url = foto['src']['medium']
                
                # Download da imagem
                img_response = requests.get(img_url, timeout=10)
                if img_response.status_code == 200:
                    img_b64 = base64.b64encode(img_response.content).decode('utf-8')
                    print(f"[PEXELS] Imagem encontrada: {foto['photographer']}")
                    return f"data:image/jpeg;base64,{img_b64}"
    except Exception as e:
        print(f"[ERRO] Pexels: {e}")
    
    return None


def buscar_multiplas_imagens_pexels(palavras_chave, num_imagens=5):
    """
    Busca múltiplas imagens relevantes na API do Pexels
    Retorna lista de caminhos locais das imagens
    """
    import tempfile
    
    if not PEXELS_API_KEY:
        print(f"[PEXELS] API key não configurada")
        return []
    
    imagens = []
    
    try:
        headers = {'Authorization': PEXELS_API_KEY}
        url = 'https://api.pexels.com/v1/search'
        params = {'query': palavras_chave, 'per_page': num_imagens}
        
        response = requests.get(url, headers=headers, params=params, timeout=10)
        if response.status_code == 200:
            dados = response.json()
            fotos = dados.get('photos', [])
            
            for i, foto in enumerate(fotos):
                try:
                    img_url = foto['src']['medium']
                    img_response = requests.get(img_url, timeout=10)
                    
                    if img_response.status_code == 200:
                        # Salvar imagem temporariamente
                        temp_dir = tempfile.gettempdir()
                        img_path = os.path.join(temp_dir, f"slide_{i}_{os.urandom(4).hex()}.jpg")
                        
                        with open(img_path, 'wb') as f:
                            f.write(img_response.content)
                        
                        imagens.append(img_path)
                        print(f"[PEXELS] Imagem {i+1} baixada: {foto['photographer']}")
                
                except Exception as e:
                    print(f"[PEXELS] Erro ao baixar imagem {i}: {e}")
                    continue
    
    except Exception as e:
        print(f"[ERRO] Pexels múltiplas imagens: {e}")
    
    if imagens:
        print(f"[PEXELS] {len(imagens)} imagens obtidas com sucesso")
    return imagens


def identificar_tipo_animacao(pergunta):
    """
    Usa IA para classificar o tipo de animação a gerar
    Retorna uma das 9 categorias pré-definidas
    """
    try:
        prompt = f"""Você é um especialista em categorizar conceitos educacionais.

Baseado na pergunta: "{pergunta}"

Responda com EXATAMENTE uma destas categorias (sem explicação adicional):
- water_cycle (ciclo da água, evaporação, condensação, chuva)
- gravity (gravidade, queda livre, movimento)
- photosynthesis (fotossíntese, plantas, luz solar)
- ecosystem (ecossistema, cadeia alimentar, predador-presa)
- space (sistema solar, planetas, órbitas)
- weather (clima, formação de tempestades, vento)
- chemical_reaction (reação química, moléculas)
- growth (crescimento, desenvolvimento, ciclo de vida)
- generic (qualquer outro tópico)

Responda apenas a categoria (sem pontuação)."""
        
        response = ollama.generate(
            model=MODEL_NAME,
            prompt=prompt,
            stream=False,
            timeout=30
        )
        categoria = response['response'].strip().lower()
        
        categorias_validas = [
            'water_cycle', 'gravity', 'photosynthesis', 'ecosystem',
            'space', 'weather', 'chemical_reaction', 'growth', 'generic'
        ]
        
        # Procurar categoria na resposta
        categoria_final = 'generic'
        for cat in categorias_validas:
            if cat in categoria:
                categoria_final = cat
                break
        
        print(f"[ANIMACAO] Tipo detectado: {categoria_final}")
        return categoria_final
    except Exception as e:
        print(f"[ERRO] Classificação: {e}")
        return 'generic'


def extrair_palavras_chave(pergunta):
    """
    Extrai 3-5 palavras-chave da pergunta
    Usa Ollama com fallback heurístico
    """
    try:
        prompt = f"""Extraia entre 3 e 5 palavras-chave curtas (SEM explicações) da pergunta.
Responda APENAS as palavras separadas por vírgula, sem pontuação no final.

Pergunta: "{pergunta}"
Palavras-chave:"""
        
        response = ollama.generate(
            model=MODEL_NAME,
            prompt=prompt,
            stream=False,
            timeout=20
        )
        raw = response.get('response', '')
        
        # Separar por vírgula ou nova linha
        parts = [
            p.strip() for p in re.split('[,\n;]+', raw)
            if p.strip() and len(p.strip()) > 1
        ]
        
        if parts:
            return parts[:5]
    except Exception as e:
        print(f"[ERRO] Extração de keywords: {e}")
    
    # Fallback: pegar palavras com mais de 2 caracteres
    tokens = [
        t for t in re.findall(r"\w+", pergunta.lower())
        if len(t) > 2
    ]
    return tokens[:5] if tokens else ['conceito', 'exemplo']


def gerar_animacao_svg(tipo, titulo):
    """
    Gera SVG animado baseado no tipo
    Retorna data URL base64 do SVG
    """
    from backend.animation_engine import (
        gerar_ciclo_agua, gerar_gravidade, gerar_fotossintese,
        gerar_ecossistema, gerar_espaco, gerar_clima,
        gerar_reacao_quimica, gerar_crescimento, gerar_generico,
        gerar_animacao_generica
    )
    
    try:
        if tipo == 'water_cycle':
            svg = gerar_ciclo_agua(titulo)
        elif tipo == 'gravity':
            svg = gerar_gravidade(titulo)
        elif tipo == 'photosynthesis':
            svg = gerar_fotossintese(titulo)
        elif tipo == 'ecosystem':
            svg = gerar_ecossistema(titulo)
        elif tipo == 'space':
            svg = gerar_espaco(titulo)
        elif tipo == 'weather':
            svg = gerar_clima(titulo)
        elif tipo == 'chemical_reaction':
            svg = gerar_reacao_quimica(titulo)
        elif tipo == 'growth':
            svg = gerar_crescimento(titulo)
        else:
            # Usar gerador genérico com ícones cartoon
            svg = gerar_animacao_generica(titulo)
        
        if svg:
            svg_bytes = svg.encode('utf-8')
            svg_b64 = base64.b64encode(svg_bytes).decode('utf-8')
            print(f"[SVG] Animação gerada ({tipo})")
            return f"data:image/svg+xml;base64,{svg_b64}"
    except Exception as e:
        print(f"[ERRO] Geração de SVG ({tipo}): {e}")
    
    return None


def gerar_video_educacional(pergunta):
    """
    Gera vídeo educacional com SLIDESHOW (2 imagens)
    - Paraleliza: IA + imagens + áudio simultâneos
    - Timeout: 60 segundos máximo
    
    Retorna: (video_b64, texto_explicacao) ou (None, None)
    """
    from backend.video_generator import VideoGenerator
    import tempfile
    import time
    from concurrent.futures import ThreadPoolExecutor, as_completed
    
    MAX_TEMPO = 60
    tempo_inicio = time.time()
    
    def tempo_restante():
        return MAX_TEMPO - (time.time() - tempo_inicio)
    
    print(f"\n[VIDEO] ⏱️  Iniciar slideshow (timeout: {MAX_TEMPO}s)")
    
    try:
        # PASSO 1: Gerar explicação (já existe)
        print(f"[VIDEO] 1️⃣  Gerando explicação...")
        texto = gerar_explicacao_ia(pergunta)
        if not texto:
            return None, None
        print(f"[VIDEO]    ✓ Explicação: {texto[:40]}...")
        
        if tempo_restante() < 50:
            print(f"[VIDEO] ⚠️  Timeout próximo ({tempo_restante():.0f}s)")
            return None, texto
        
        # PASSO 2-3: Paralelizar imagens + áudio
        print(f"[VIDEO] 2️⃣  Parallelizando: imagens + áudio...")
        
        palavras = extrair_palavras_chave(pergunta)
        busca = ' '.join(palavras[:2]) if palavras else pergunta
        
        def baixar_imagens():
            return buscar_multiplas_imagens_pexels(busca, num_imagens=2)
        
        def gerar_audio():
            return gerar_audio_tts(texto)
        
        with ThreadPoolExecutor(max_workers=2) as executor:
            future_img = executor.submit(baixar_imagens)
            future_aud = executor.submit(gerar_audio)
            
            imagens_paths = future_img.result(timeout=20)
            audio_b64 = future_aud.result(timeout=20)
        
        if not imagens_paths or not audio_b64:
            print(f"[VIDEO]    ✗ Imagens ou áudio falharam")
            if imagens_paths:
                for img in imagens_paths:
                    VideoGenerator.limpar_temp(img)
            return None, texto
        
        print(f"[VIDEO]    ✓ {len(imagens_paths)} imagens + áudio prontos")
        
        if tempo_restante() < 30:
            print(f"[VIDEO] ⚠️  Timeout próximo ({tempo_restante():.0f}s)")
            for img in imagens_paths:
                VideoGenerator.limpar_temp(img)
            return None, texto
        
        # PASSO 4: Compilar slideshow
        print(f"[VIDEO] 3️⃣  Compilando slideshow com FFmpeg...")
        temp_dir = tempfile.gettempdir()
        audio_path = os.path.join(temp_dir, f"aud_{os.urandom(3).hex()}.mp3")
        video_path = os.path.join(temp_dir, f"vid_{os.urandom(3).hex()}.mp4")
        
        with open(audio_path, 'wb') as f:
            f.write(base64.b64decode(audio_b64))
        
        resultado = VideoGenerator.compilar_slideshow(
            imagens_paths,
            audio_path,
            fps=1,
            output_path=video_path
        )
        
        if not resultado:
            print(f"[VIDEO]    ✗ FFmpeg falhou")
            VideoGenerator.limpar_temp(audio_path)
            for img in imagens_paths:
                VideoGenerator.limpar_temp(img)
            return None, texto
        
        print(f"[VIDEO]    ✓ Slideshow compilado")
        
        # PASSO 5: Converter para base64 (rápido)
        print(f"[VIDEO] 4️⃣  Finalizando (base64)...")
        video_b64 = VideoGenerator.video_para_base64(video_path)
        
        # Limpeza
        VideoGenerator.limpar_temp(audio_path)
        VideoGenerator.limpar_temp(video_path)
        for img in imagens_paths:
            VideoGenerator.limpar_temp(img)
        
        tempo_final = time.time() - tempo_inicio
        print(f"[VIDEO] ✅ SUCESSO: vídeo em {tempo_final:.1f}s\n")
        
        return video_b64, texto
    
    except Exception as e:
        print(f"[VIDEO] ❌ ERRO: {e}\n")
        return None, None
