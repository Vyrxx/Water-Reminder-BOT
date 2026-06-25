import telebot
import schedule
import re
import time

bot = telebot.TeleBot("8506710372:AAF443mH3j92MRW34fY3Go77zQs0DdvTYDY")
#bot  = t.me/sigmatropismbot
users = {}

def reminder(message):
    bot.send_message(message.chat.id, 'Не забывайте пить воду!')

def reset(message):
    for id in users:
        id[message.chat.id]['drank'] = 0


@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(message.chat.id, 'Привет! Я бот, который будет следить за вашим водным балансом.\nНапоминание о воде по умолчанию 1час и норма 2л.  Команды: /help')
    users[message.chat.id] = {}
    users[message.chat.id]['time'] = 5
    users[message.chat.id]['drank'] = 0
    users[message.chat.id]['need'] = 2000

    timerr = int(users[message.chat.id]['time'])
    schedule.every(timerr).hours.do(reminder, message = message)

    schedule.every().day.at("10:30").do(reset, message = message)

    while True:
        schedule.run_pending()
        time.sleep(1)

@bot.message_handler(func=lambda message: message.text.startswith("/setreminder"))
def setreminder(message):
    match = re.match(r'/setreminder (\d)', message.text)
    if match:
        time = int(match.group(1))
        if time == 0:
            bot.send_message(message.chat.id, 'Нельзя поставить на 0')
        else:
            users[message.chat.id]['time'] = time
            bot.send_message(message.chat.id, f'Вы успешно поставили напоминание о воде на {time}ч.')
    else:
        bot.send_message(message.chat.id, 'Неправильное использование команды: /setreminder Время(в часах)')

@bot.message_handler(func=lambda message: message.text.startswith("/drank"))
def drank(message):
    match = re.match(r'/drank (\d{1,4})', message.text)
    if match:
        userdrank = users[message.chat.id]['drank']
        drank = int(match.group(1))
        if drank == 0:
            bot.send_message(message.chat.id, 'Вы ничего не пили')
        else:
            users[message.chat.id]['drank'] = drank + userdrank
            bot.send_message(message.chat.id, f'Вы попили {drank}мл воды.')
    else:
        bot.send_message(message.chat.id, 'Неправильное использование команды: /drank Вода(в мл)')

@bot.message_handler(func=lambda message: message.text.startswith("/need"))
def need(message):
    match = re.match(r'/need (\d{1,4})', message.text)
    if match:
        need = int(match.group(1))
        if need == 0:
            bot.send_message(message.chat.id, 'Нельзя поставить на 0!')
        else:
            users[message.chat.id]['need'] = need
            bot.send_message(message.chat.id, f'Вы успешно поменяли норму на {need}мл.')
    else:
        bot.send_message(message.chat.id, 'Неправильное использование команды: /drank Вода(в мл)')


@bot.message_handler(commands=['status'])
def status(message):
    drank = users[message.chat.id]['drank']
    need = users[message.chat.id]['need']
    nowneed = need - drank
    if nowneed > 0:
        bot.send_message(message.chat.id, f'За день выпито {drank}/{need}.\nВам осталось выпить еще  {nowneed}мл')
    elif nowneed == 0:
        bot.send_message(message.chat.id, f'Вы выпили за день достаточное количество воды! {drank}/{need}')
    else:
        bot.send_message(message.chat.id, f'За день выпито {drank}/{need}.\nВы превысили норму на {nowneed}мл')

@bot.message_handler(commands=['help'])
def help(message):
    bot.send_message(message.chat.id, 'Записать сколько воды выпили - /drank Выпитое кол. воды(в мл).\nПоставить время на напоминание /setreminder Время(в часах).\nСтатус - /status.\nПоменять норму - /need Вода(в мл)')

bot.polling()