import os
import time
import asyncio
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from playwright.async_api import async_playwright

# Token Anda sudah dimasukkan di sini
TOKEN = "9193069201:AAG6ChUnEaZMPStUcnug_z77RKqiW7J8Lio"

async def get_google_cookies(email, password):
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True) 
        context = await browser.new_context()
        page = await context.new_page()
        try:
            await page.goto("https://accounts.google.com/")
            await page.fill('input[type="email"]', email)
            await page.click('button[type="button"]')
            await page.wait_for_timeout(3000)
            await page.fill('input[type="password"]', password)
            await page.click('button[type="button"]')
            await page.wait_for_timeout(5000)
            if "mail.google.com" in page.url or "myaccount.google.com" in page.url:
                cookies = await context.cookies()
                cookie_string = ""
                for cookie in cookies:
                    cookie_string += f"{cookie['name']}={cookie['value']}; "
                await browser.close()
                return True, cookie_string
            else:
                await browser.close()
                return False, "Gagal login. Mungkin butuh verifikasi (CAPTCHA/2FA)."
        except Exception as e:
            await browser.close()
            return False, str(e)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🤖 Bot Pengambil Cookie\nKirim format: email|password")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    if "|" not in text:
        await update.message.reply_text("❌ Format salah. Gunakan email|password")
        return
    email, password = text.split("|", 1)
    email = email.strip()
    password = password.strip()
    msg = await update.message.reply_text(f"⏳ Memproses akun: {email}...")
    success, result = await get_google_cookies(email, password)
    if success:
        filename = f"cookies_{email.split('@')[0]}.txt"
        with open(filename, "w") as f:
            f.write(result)
        await msg.edit_text("✅ Berhasil mengambil cookie!")
        await update.message.reply_document(document=open(filename, 'rb'), filename=filename)
        os.remove(filename)
    else:
        await msg.edit_text(f"❌ Gagal: {result}")

def main():
    application = Application.builder().token(TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("Bot berjalan...")
    application.run_polling()

if __name__ == '__main__':
    main()
