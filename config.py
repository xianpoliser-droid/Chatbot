import os
TOKEN = os.environ.get("TOKEN", "")
CHAT_CHANNEL_ID = int(os.environ.get("CHAT_CHANNEL_ID", "0"))
MIN_TRAIN_LENGTH = 2
REPLY_ALWAYS = True
