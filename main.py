import discord
from discord.ext import commands
import random
import asyncio
import re
from config import TOKEN, CHAT_CHANNEL_ID, MIN_TRAIN_LENGTH, REPLY_ALWAYS
from brain import learn, generate, learn_fact, recall_fact, brain_size

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="||DISABLED||", intents=intents)

def strip_emoji(text: str) -> str:
    pattern = re.compile(
        "["
        u"\U0001F600-\U0001F64F"
        u"\U0001F300-\U0001F5FF"
        u"\U0001F680-\U0001F6FF"
        u"\U0001F1E0-\U0001F1FF"
        u"\U00002700-\U000027BF"
        u"\U0001F900-\U0001F9FF"
        u"\U00002600-\U000026FF"
        u"\U0001FA00-\U0001FA6F"
        u"\U0001FA70-\U0001FAFF"
        "]+", flags=re.UNICODE
    )
    return pattern.sub("", text).strip()

def clean_input(text: str) -> str:
    text = re.sub(r"<@[!&]?\d+>", "", text)
    text = re.sub(r"<#\d+>", "", text)
    text = re.sub(r"<a?:\w+:\d+>", "", text)
    text = re.sub(r"http\S+", "", text)
    return text.strip()

@bot.event
async def on_ready():
    print(f"[+] Online: {bot.user}")
    await bot.change_presence(
        activity=discord.Activity(
            type=discord.ActivityType.listening,
            name="and learning"
        )
    )

@bot.event
async def on_message(msg: discord.Message):
    if msg.author.bot:
        return
    if msg.channel.id != CHAT_CHANNEL_ID:
        return
    raw = msg.content.strip()
    if not raw:
        return
    content = clean_input(raw)
    if not content:
        return
    words = content.split()
    if len(words) >= MIN_TRAIN_LENGTH:
        learn(content)
    if len(words) >= 4:
        learn_fact(content)
    async with msg.channel.typing():
        await asyncio.sleep(random.uniform(0.6, 1.8))
        blend = None
        if random.random() < 0.25:
            blend = recall_fact(seed=content)
        response = generate(
            seed=blend if blend else content,
            length=random.randint(8, 24)
        )
        if response:
            learn(response)
            clean = strip_emoji(response)
            if clean:
                await msg.channel.send(clean)

bot.run(TOKEN)
