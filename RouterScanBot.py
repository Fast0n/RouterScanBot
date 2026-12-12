import os
import subprocess
import sys
from time import sleep

import requests
import telepot
import validators
from telepot.namedtuple import ReplyKeyboardMarkup

import settings
from settings import token, mac_address, start_msg

# Interfaccia di rete per arp-scan (sovrascrivibile in settings.py)
interface = getattr(settings, "interface", "en0")

# Chat autorizzate: il bot espone la rete di casa, quindi va limitato.
# Lista vuota = nessuna restrizione (comportamento precedente).
allowed_chat_ids = set(getattr(settings, "allowed_chat_ids", []))


def is_allowed(chat_id):
    return not allowed_chat_ids or chat_id in allowed_chat_ids


def load_names():
    """Scarica la lista MAC -> nome; dizionario vuoto se non disponibile."""
    if not validators.url(mac_address):
        return {}
    try:
        data = requests.get(mac_address, timeout=15).json()
        return data['data']['macaddress'][0]
    except (requests.RequestException, ValueError, KeyError, IndexError):
        return {}


def scan(chat_id):
    names = load_names()

    try:
        raw = subprocess.run(["arp-scan", "--interface=" + interface, "--localnet"],
                             capture_output=True, text=True, timeout=120).stdout
    except (OSError, subprocess.TimeoutExpired) as e:
        bot.sendMessage(chat_id, "Scansione non riuscita: " + str(e))
        return

    final = ""
    count = 0
    for line in raw.splitlines():
        parts = line.split("\t")
        # Le righe dei dispositivi sono: IP \t MAC \t produttore
        if len(parts) < 3 or not validators.ipv4(parts[0]):
            continue
        ip, mac, desc = parts[0], parts[1], parts[2]
        name = names.get(mac, "Modem" if ip.endswith(".1") else "Sconosciuto")
        final += ("[" + ip + "](" + ip + ") *" + name +
                  "*\n```" + mac + "``` _" + desc + "_\n\n")
        count += 1

    msg = "*IP\t| Nome\t|Mac Address\t| Tecnologia\n\n*" + final + \
        "`Dispositivi: " + str(count) + "`"
    if names:
        msg += "\n\nFonte ([Qui](" + mac_address + "))"
    bot.sendMessage(chat_id, msg, parse_mode='Markdown')


def speedtest(chat_id):
    sent = bot.sendMessage(
        chat_id, "SpeedTest in corso...\nIl tempo varia in base alla tua connessione")
    edited = telepot.message_identifier(sent)
    try:
        # --simple restituisce solo Ping/Download/Upload, niente parsing fragile
        raw = subprocess.run(["speedtest", "--simple"], capture_output=True,
                             text=True, timeout=180).stdout.strip()
    except (OSError, subprocess.TimeoutExpired) as e:
        raw = ""
        print(e)
    bot.editMessageText(edited, raw or "SpeedTest non riuscito")


def on_chat_message(msg):
    content_type, chat_type, chat_id = telepot.glance(msg)
    if content_type != 'text':
        return
    if not is_allowed(chat_id):
        bot.sendMessage(chat_id, "Non sei autorizzato a usare questo bot")
        return

    command_input = msg['text']

    if command_input == '/start':
        markup = ReplyKeyboardMarkup(keyboard=[["📡Scansiona", "📈Speedtest"]], resize_keyboard=True,
                                     one_time_keyboard=True)
        bot.sendMessage(chat_id, start_msg, reply_markup=markup)

    elif command_input in ('/scan', "📡Scansiona"):
        scan(chat_id)

    elif command_input in ('/speedtest', "📈Speedtest"):
        speedtest(chat_id)


# Main
print("Avvio RouterScanBot")

# PID file
pid = str(os.getpid())
pidfile = "/tmp/RouterScanBot.pid"

# Check if PID exist
if os.path.isfile(pidfile):
    print("%s already exists, exiting!" % pidfile)
    sys.exit()

# Create PID file
with open(pidfile, 'w') as f:
    f.write(pid)

# Start working
try:
    bot = telepot.Bot(token)
    bot.message_loop(on_chat_message)
    while True:
        sleep(10)
finally:
    os.unlink(pidfile)
