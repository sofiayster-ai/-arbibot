# 🤖 ArbiBot — Caçador de Oportunidades

Bot do Telegram que analisa anúncios e identifica oportunidades de arbitragem.

## ✅ Como colocar no ar (Railway — Grátis)

### 1. Criar conta no Railway
- Acesse: https://railway.app
- Clique em "Login with GitHub"
- Crie uma conta GitHub se não tiver (grátis)

### 2. Subir o código
- Acesse: https://github.com/new
- Crie um repositório chamado `arbibot`
- Faça upload dos arquivos: bot.py, requirements.txt, Procfile

### 3. Criar projeto no Railway
- Em railway.app, clique em "New Project"
- Escolha "Deploy from GitHub repo"
- Selecione o repositório `arbibot`

### 4. Configurar variáveis de ambiente
No Railway, vá em "Variables" e adicione:

```
TELEGRAM_TOKEN = seu_token_do_telegram
ANTHROPIC_API_KEY = sua_chave_da_anthropic
CIDADE = São Paulo, SP
```

### 5. Obter chave da Anthropic
- Acesse: https://console.anthropic.com
- Crie uma conta grátis
- Vá em "API Keys" e gere uma chave
- Copie e cole no Railway

### 6. Deploy
- O Railway faz deploy automático
- Em ~2 minutos o bot estará online 24/7

## 💬 Comandos do Bot

| Comando | Descrição |
|---|---|
| /start | Iniciar o bot |
| /ajuda | Ver instruções |
| /cidade São Paulo, SP | Mudar cidade |

## 🔍 Como usar
1. Abra o Telegram e acesse seu bot
2. Cole o texto de qualquer anúncio (OLX, Facebook, WhatsApp...)
3. Receba análise completa em segundos!
