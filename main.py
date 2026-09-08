import discord
from discord.ext import commands
import logging
from dotenv import load_dotenv
import os
from steam_checker import PriceChecker
from find_game import FindGame

file_path = "new_file.csv"
load_dotenv()
token = os.getenv('DISCORD_TOKEN')

handler = logging.FileHandler(filename='discord.log', encoding='utf-8', mode='w')
intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix='/', intents = intents)

@bot.event
async def on_ready():
    print(f"We are ready to go, in {bot.user.name}")



@bot.command()
async def price(ctx, *, msg):

    game = FindGame(msg.lower())
    appid = game.retrieve_data(file_path)

    price = PriceChecker(appid)
    game_name, original_price, discounted_price, discount, thumbnail = price.getPrice()

    embed = discord.Embed(title= game_name, description=f'Price of: {msg}', color=discord.Color.red())
    embed.set_thumbnail(url = thumbnail)
    embed.add_field(name ="Price: ", value = original_price)
    price_message = await ctx.send(embed=embed)


bot.run(token, log_handler=handler, log_level=logging.DEBUG)