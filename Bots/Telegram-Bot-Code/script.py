from telegram.ext import Updater, CommandHandler, MessageHandler, Filters

# Replace 'YOUR_BOT_TOKEN' with your actual bot token
BOT_TOKEN = 'YOUR_BOT_TOKEN'

# Define the function for the /start command


def start(update, context):
    update.message.reply_text(
        "Hello! I'm your Telegram bot. How can I assist you?")

# Define the function to respond to user messages


def reply_to_message(update, context):
    user_message = update.message.text
    response = f"You said: {user_message}"
    update.message.reply_text(response)


def main():
    updater = Updater(token=BOT_TOKEN, use_context=True)
    dispatcher = updater.dispatcher

    # Create a handler for the /start command
    start_handler = CommandHandler('start', start)
    dispatcher.add_handler(start_handler)

    # Create a handler for user messages
    message_handler = MessageHandler(
        Filters.text & ~Filters.command, reply_to_message)
    dispatcher.add_handler(message_handler)

    # Start the bot and run until Ctrl+C
    updater.start_polling()
    updater.idle()


if __name__ == '__main__':
    main()
