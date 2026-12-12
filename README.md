# RouterScanBot

Semplice Bot Telegram per la visualizzazione dei dispositivi connessi nel tuo modem e per lanciare uno speedtest.

## Requisiti

- Python 3
- `arp-scan` (`sudo apt install arp-scan`); il bot deve poterlo eseguire (di solito serve root)

## Installazione

```bash
git clone https://github.com/Fast0n/RouterScanBot.git
cd RouterScanBot
pip install -r requirements.txt
cp settings_dist.py settings.py
python3 RouterScanBot.py
```

In `settings.py`:

- `token`: token del bot (da BotFather)
- `interface`: interfaccia di rete per arp-scan (`en0`, `eth0`, `wlan0`…)
- `allowed_chat_ids`: **inserisci il tuo chat ID**, altrimenti chiunque trovi il bot può vedere i dispositivi della tua rete
- `mac_address`: URL facoltativo con i nomi dei dispositivi

## Lista nomi dispositivi

```
{
   "data":{
      "macaddress":[
         {
            "aa:bb:cc:dd:ee:ff":"Smartphone",
            "11:22:33:44:55:66":"PC"
         }
      ]
   }
}
```
Consigliato pastebin.com (link "raw").

# Dona per il progetto
Per la creazione di questo progetto è stato investito del tempo, se ritieni che sia utile dona allo sviluppatore.

[![Donate](https://img.shields.io/badge/Dona-PayPal-009cde.svg?style=flat-square)](https://www.paypal.me/fast0n/)
