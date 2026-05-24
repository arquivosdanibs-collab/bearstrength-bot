import asyncio
import aiohttp
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
import os
from datetime import datetime

# Configuração
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
BINANCE_API = "https://api.binance.com/api/v3/ticker/price?symbol=BTCUSDT"

# Menu com botões
def menu_principal():
    keyboard = [
        [InlineKeyboardButton("5m", callback_data="5m"), InlineKeyboardButton("10m", callback_data="10m"), InlineKeyboardButton("30m", callback_data="30m")],
        [InlineKeyboardButton("1h", callback_data="1h"), InlineKeyboardButton("2h", callback_data="2h"), InlineKeyboardButton("4h", callback_data="4h")],
        [InlineKeyboardButton("1d", callback_data="1d"), InlineKeyboardButton("7d", callback_data="7d"), InlineKeyboardButton("30d", callback_data="30d")],
    ]
    return InlineKeyboardMarkup(keyboard)

# Buscar preço do BTC
async def buscar_preco():
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(BINANCE_API) as resp:
                if resp.status == 200:
                    dados = await resp.json()
                    return float(dados["price"])
    except:
        return None
    return None

# Comando /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🐻 **BearStrength ativado!**\n\n"
        "Bot de análise do BTC/USDT em tempo real.\n\n"
        "📊 **Escolha o timeframe:**",
        parse_mode="Markdown",
        reply_markup=menu_principal()
    )

# Análise
async def analise(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    timeframe = query.data
    await query.edit_message_text(f"⏳ Buscando preço do BTC no timeframe {timeframe}...")
    
    preco = await buscar_preco()
    
    if preco:
        resposta = f"""📊 **BearStrength – BTC/USDT**
⏱️ Timeframe: **{timeframe}**

💰 Preço atual: **${preco:,.0f}**

🧠 **Analista:** 
*\"O mercado está em movimento. Use stop-loss e gerencie seu risco.\"*

⚠️ Isso não é recomendação de compra/venda."""
        
        await query.edit_message_text(resposta, parse_mode="Markdown", reply_markup=menu_principal())
    else:
        await query.edit_message_text("❌ Erro ao buscar dados. Tente novamente.", reply_markup=menu_principal())

# Comando /todos
async def todos(update: Update, context: ContextTypes.DEFAULT_TYPE):
    preco = await buscar_preco()
    if preco:
        await update.message.reply_text(f"📈 **BTC/USDT: ${preco:,.0f}**\n\n✅ Bot funcionando!\n📊 Digite /start para o menu.")
    else:
        await update.message.reply_text("❌ Erro ao buscar dados.")

# Main
def main():
    if not TELEGRAM_TOKEN:
        print("❌ Token não configurado!")
        return
    
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("todos", todos))
    app.add_handler(CallbackQueryHandler(analise))
    
    print("🐻 BearStrength rodando...")
    app.run_polling()

if __name__ == "__main__":
    main()
