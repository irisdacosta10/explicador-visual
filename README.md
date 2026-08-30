# 🎨 Explicador Visual

**Projeto académico individual — Sistemas Multimédia**

Aplicação multimédia que recebe uma pergunta do utilizador e devolve uma **explicação multimodal**: texto explicativo, narração em áudio e uma sequência de imagens sincronizada, apresentada num slideshow no navegador. O objetivo é ajudar estudantes a compreender conteúdos educativos combinando IA, síntese de voz e apresentação visual.

## 🧩 Arquitetura

Modelo cliente–servidor, com separação clara entre frontend e backend, comunicando via API RESTful (JSON):

```
Utilizador → Frontend → POST /generate → Backend
Backend → LLM local (Ollama) → gTTS → PIL
Resposta JSON → Frontend monta slideshow + áudio
```

- **Frontend:** interface web estática (HTML/CSS/JavaScript)
- **Backend:** serviço em Python (Flask), responsável pela lógica de negócio
- **Formato de intercâmbio:** JSON + Base64 (para áudio e imagens)

## ⚙️ Funcionalidades

- Receção da pergunta do utilizador
- Geração de texto explicativo via LLM local
- Conversão de texto em áudio (gTTS)
- Criação de ilustrações placeholder (Pillow/PIL)
- Apresentação em slideshow sincronizado com áudio

## 🛠️ Tecnologias

- Python + Flask
- Ollama, com modelo local leve (`phi`)
- gTTS (Google Text-to-Speech)
- Pillow (PIL)
- HTML5 / JavaScript

## 📁 Estrutura do projeto

- `index.html` — interface
- `script.js` — consumo da API
- `server.py` — lógica do servidor
- módulos de geração de áudio e imagens

## 🔍 Decisões técnicas

| Problema | Decisão | Justificação |
|---|---|---|
| Quotas OpenAI/Gemini | Migrar para Ollama local | Funcionamento offline e gratuito |
| Pouca RAM disponível | Usar modelo `phi` | Mais leve e compatível |
| Erros com `moviepy` | Remover geração de MP4 | Simplificar o pipeline |
| Necessidade de imagens | Placeholders com PIL | Protótipo determinístico |

## ⚠️ Limitações conhecidas

- Modelo local (`phi`) tem compreensão semântica limitada, com respostas por vezes confusas — mas é gratuito e funciona offline
- gTTS produz voz robótica, sem personalização nem sincronização labial
- As imagens geradas com PIL são placeholders, não ilustrações reais
- Arquitetura síncrona (Flask): uma segunda geração fica bloqueada até a primeira terminar

## 🚀 Possíveis melhorias futuras

- Pipeline assíncrono com fila de tarefas (job id + polling)
- Geração real de imagens (ex.: Stable Diffusion local)
- Síntese de voz mais avançada
- Cache e histórico de gerações
- Autenticação por tokens

## 👩‍💻 Autoria

Desenvolvido individualmente por **Íris João**, no âmbito da disciplina de Sistemas Multimédia (2025/2026).
