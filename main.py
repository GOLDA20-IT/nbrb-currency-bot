import os
import telebot
import requests
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")
bot = telebot.TeleBot(TOKEN)

CURRENCIES = {
    'USD': 'Доллар США',
    'EUR': 'Евро',
    'RUB': 'Российский рубль',
    'PLN': 'Польский злотый',
    'CNY': 'Китайский юань',
}

def get_byn_rate(currency_code):
    """Получает официальный курс валюты к белорусскому рублю (API Нацбанка РБ)."""
    base = 'https://api.nbrb.by'
    url = f"{base}/exrates/rates/{currency_code}?parammode=2"
    try:
        response = requests.get(url,timeout=5)
        response.raise_for_status()
        data = response.json()

        rate = data['Cur_OfficialRate']
        scale = data['Cur_Scale']
        return rate, scale
    except requests.exceptions.RequestException:
        return None, None
@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    text = (
        "Привет! Я бот-конвертер валют (по курсу НБ РБ).\n"
        "Нажмите на команду, чтобы узнать курс:\n"
        "/usd - Курс доллара\n"
        "/eur - Курс евро\n"
        "/rub - Курс российского рубля\n"
        "/pln - Курс польского злотого\n"
        "/cny - Курс китайского юаня\n"

    )
    bot.reply_to(message, text)

@bot.message_handler(commands=['usd', 'eur', 'rub', 'pln', 'cny'])
def send_rate(message):
    code = message.text[1:].upper()
    rate, scale = get_byn_rate(code)
    if rate:
        name = CURRENCIES.get(code,code)
        bot.reply_to(message, f"{name}  ({scale} {code}) = {rate} BYN")
    else:
        bot.reply_to(message, "Не удалось получить курс.Попробуйте чуть позже. ")
@bot.message_handler(content_types=['text'])
def convert(message):
    parts = message.text.strip().split()
    if len(parts) != 2:
        bot.reply_to(message,'Напишите сумму через пробел,например: 100 USD/EUR/PLN/CNY или 1000 RUB')
        return
    try:
        amount = float(parts[0])
    except ValueError:
        bot.reply_to(message,'Первым должно быть число,например: 100 USD/EUR или 30000 RUB ')
        return
    code = parts[1].upper()
    if code not in CURRENCIES:
        bot.reply_to(message,'Я пока знаю только USD/EUR/RUB/PLN/CNY')
        return
    rate, scale = get_byn_rate(code)
    if rate:
        result = round((amount / scale) * rate, 2)
        bot.reply_to(message,f'{amount} {code} = {result} BYN' )
    else:
        bot.reply_to(
            message,'Не удалось получить курс.Попробуйте чуть позже'
        )


print("Бот запущен и готов к работе!")
bot.polling(none_stop=True)