import os

from twilio.rest import Client
from telethon import TelegramClient
import requests
from telethon.tl.types import InputPeerChat
from telethon.tl.functions.messages import ImportChatInviteRequest

# Telegram API credentials (https://my.telegram.org), read from the environment
api_id = int(os.environ.get("TELEGRAM_API_ID", "0"))
api_hash = os.environ.get("TELEGRAM_API_HASH", "")

# Twilio API credentials
account_sid = os.environ.get("TWILIO_ACCOUNT_SID", "")
auth_token = os.environ.get("TWILIO_AUTH_TOKEN", "")
twilio_client = Client(account_sid, auth_token)

# Telegram API client setup
telegram_client = TelegramClient('session_name', api_id, api_hash)
telegram_client.start()


def send_telegram_message(chat_id, message):
    chat = InputPeerChat(chat_id)
    telegram_client.send_message(chat, message)


def send_twilio_sms(to_phone_number, message):
    twilio_client.messages.create(
        to=to_phone_number, from_='##########', body=message)


def make_twilio_call(to_phone_number):
    twilio_client.calls.create(
        url='http://demo.twilio.com/docs/voice.xml', to=to_phone_number, from_='#############')


def check_sites(site_list, chat_id):
    for site in site_list:
        print(site)
        r = requests.head(site)
        if r.status_code == 200:
            send_telegram_message(chat_id, site + " returned 200")
        else:
            send_telegram_message(
                chat_id, "Oops " + site + " is not available at the moment")
            send_twilio_sms("#####", "The " + site + " is not responding now")
            make_twilio_call('############')


if __name__ == '__main__':
    # Define the site list and chat ID here
    site_list = ['http://example.com', 'http://example2.com']
    chat_id = 123456789  # Replace with the actual chat ID
    check_sites(site_list, chat_id)
