import os
import httpx
import json
import asyncio
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

# ============================================
# CONFIGURAÇÕES
# ============================================
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN", "SEU_TOKEN_AQUI")
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "SUA_CHAVE_AQUI")
CIDADE_PADRAO = os.environ.get("CIDADE", "São Paulo, SP")

# ============================================
# ANÁLISE COM IA
# ============================================
async def analisar_anuncio(texto: str, cidade: str) -> dict:
    prompt = f"""Você é um especialista em arbitragem de produtos usados no Brasil.

REGIÃO DO COMPRADOR: {cidade}

ANÚNCIO RECEBIDO:
\"\"\"
{texto}
\"\"\"

Analise este anúncio e responda APENAS em JSON válido (sem markdown, sem texto extra):

{{
  "produto": "nome completo do produto",
  "preco_anunciado": "valor em reais ou 'não informado'",
  "preco_mercado_regional": "faixa de preço usado em {cidade}",
  "lucro_estimado": "lucro líquido estimado em reais",
  "margem_percentual": "ex: 28%",
  "liquidez": "Alta ou Média ou Baixa",
  "nivel": "alta ou media ou baixa",
  "vale_comprar": true ou false,
  "sinais_oportunidade": ["sinais positivos do anúncio"],
  "riscos": ["riscos ou alertas, vazio se não houver"],
  "estrategia": "como revender, onde, por quanto e em quanto tempo",
  "preco_revenda_sugerido": "valor sugerido para revenda",
  "tempo_estimado_venda": "ex: 2-5 dias"
}}

Seja preciso com preços regionais brasileiros de 2024-2025."""

    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "x-api-key": ANTHROPIC_API_KEY,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json"
            },
            json={
                "model": "claude-sonnet-4-20250514",
                "max_tokens": 1000,
                "messages": [{"role": "user", "content": prompt}]
            }
        )
        data = response.json()
        text = data["content"][0]["text"]
        clean = text.replace("```json", "").replace("```", "").strip()
        return json.loads(clean)

# ============================================
# FORMATAR RESPOSTA
# ============================================
def formatar_resposta(r: dict) -> str:
    nivel = r.get("nivel", "baixa")
    
    if nivel == "alta":
        emoji_nivel = "🔥 OPORTUNIDADE ALTA"
    elif nivel == "media":
        emoji_nivel = "⚠️ OPORTUNIDADE MÉDIA"
    else:
        emoji_nivel = "❌ NÃO VALE A PENA"

    liquidez_bar = {"Alta": "████████░░", "Média": "█████░░░░░", "Baixa": "██░░░░░░░░"}
    bar = liquidez_bar.get(r.get("liquidez", "Baixa"), "██░░░░░░░░")

    sinais = ""
    for s in r.get("sinais_oportunidade", []):
        sinais += f"  ✅ {s}\n"

    riscos = ""
    for risk in r.get("riscos", []):
        riscos += f"  🚨 {risk}\n"

    vale = "✅ SIM, COMPRA!" if r.get("vale_comprar") else "❌ NÃO VALE"

    msg = f"""
{emoji_nivel}

📦 *{r.get('produto', 'Produto')}*

💰 *Preço anunciado:* {r.get('preco_anunciado', '-')}
📊 *Mercado regional:* {r.get('preco_mercado_regional', '-')}
💸 *Lucro estimado:* {r.get('lucro_estimado', '-')} ({r.get('margem_percentual', '-')})
🏷️ *Revender por:* {r.get('preco_revenda_sugerido', '-')}
⏱️ *Tempo de venda:* {r.get('tempo_estimado_venda', '-')}

⚡ *Liquidez:* {r.get('liquidez', '-')}
{bar}
"""

    if sinais:
        msg += f"\n✅ *Sinais de oportunidade:*\n{sinais}"

    if riscos:
        msg += f"\n🚨 *Riscos:*\n{riscos}"

    msg += f"""
🧠 *Estratégia:*
{r.get('estrategia', '-')}

━━━━━━━━━━━━━━━━━━
*Vale comprar? {vale}*
"""
    return msg

# ============================================
# HANDLERS DO BOT
# ============================================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🤖 *ArbiBot — Caçador de Oportunidades*\n\n"
        "Cole aqui o texto de qualquer anúncio\\!\n\n"
        "Funciona com OLX, Facebook Marketplace, WhatsApp, Mercado Livre — qualquer texto\\!\n\n"
        "Eu analiso e te digo se vale comprar e como lucrar 🔥\n\n"
        "💡 *Comandos:*\n"
        "/cidade — mudar sua cidade\n"
        "/ajuda — ver instruções",
        parse_mode="MarkdownV2"
    )

async def ajuda(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📋 *Como usar o ArbiBot:*\n\n"
        "1\\. Cole o texto do anúncio aqui\n"
        "2\\. Aguarde a análise \\(~5 segundos\\)\n"
        "3\\. Receba a avaliação completa\n\n"
        "✅ *Funciona com qualquer texto:*\n"
        "• Descrição do produto\n"
        "• Preço pedido\n"
        "• Localização do vendedor\n"
        "• Condição do produto\n\n"
        "⚙️ Use /cidade para configurar sua região",
        parse_mode="MarkdownV2"
    )

async def cidade(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.args:
        nova_cidade = " ".join(context.args)
        context.user_data["cidade"] = nova_cidade
        await update.message.reply_text(f"✅ Cidade atualizada para: *{nova_cidade}*", parse_mode="Markdown")
    else:
        cidade_atual = context.user_data.get("cidade", CIDADE_PADRAO)
        await update.message.reply_text(
            f"📍 Sua cidade atual: *{cidade_atual}*\n\n"
            f"Para mudar, use:\n`/cidade São Paulo, SP`",
            parse_mode="Markdown"
        )

async def analisar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    texto = update.message.text.strip()
    
    if len(texto) < 20:
        await update.message.reply_text(
            "⚠️ Anúncio muito curto!\n\nCole mais detalhes do produto, como:\n• Nome do produto\n• Preço\n• Condição\n• Localização"
        )
        return

    cidade = context.user_data.get("cidade", CIDADE_PADRAO)
    
    msg_aguarde = await update.message.reply_text("🔍 Analisando anúncio...")

    try:
        resultado = await analisar_anuncio(texto, cidade)
        resposta = formatar_resposta(resultado)
        await msg_aguarde.delete()
        await update.message.reply_text(resposta, parse_mode="Markdown")
    except json.JSONDecodeError:
        await msg_aguarde.edit_text("❌ Erro ao processar. Tente colar mais detalhes do anúncio.")
    except Exception as e:
        await msg_aguarde.edit_text(f"❌ Erro: {str(e)}\n\nTente novamente em instantes.")

# ============================================
# INICIAR BOT
# ============================================
def main():
    print("🤖 ArbiBot iniciando...")
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("ajuda", ajuda))
    app.add_handler(CommandHandler("cidade", cidade))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, analisar))
    
    print("✅ Bot rodando!")
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()
