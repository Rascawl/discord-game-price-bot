import discord
from discord import app_commands
from discord.ext import commands, tasks
import logging
from dotenv import load_dotenv
import os
import asyncio
from steam_checker import PriceChecker
from find_game import FindGame, load_games, search, update_games

file_path = "new_file.csv"
load_dotenv()
token = os.getenv('DISCORD_TOKEN')
API_KEY = os.getenv("STEAM_API_KEY")

handler = logging.FileHandler(filename='discord.log', encoding='utf-8', mode='w')
intents = discord.Intents.default()


bot = commands.Bot(command_prefix='!', intents = intents)

@tasks.loop(hours=24)
async def refresh_games():
    try: 
        added = await asyncio.to_thread(update_games, file_path, API_KEY)
        print(f"Added {added} new games")
    except Exception as e:
        print("Game List update Failed", e)

@bot.event
async def setup_hook():
    load_games(file_path)
    refresh_games.start()
    await bot.tree.sync()

@bot.event
async def on_ready():
    print(f"We are ready to go, in {bot.user.name}")

@bot.tree.command(name = "price", description="Check a game's steam price")
@app_commands.describe(game="Name of the game")
async def price(interaction: discord.Interaction, game: str):

    await interaction.response.defer()
    finder = FindGame(game.lower())
    appid = finder.retrieve_data(file_path)

    if appid is None:
        await interaction.followup.send("Game not Found")
        return

    checker = PriceChecker(appid)
    game_name, original_price, discounted_price, discount, thumbnail = checker.getPrice()

    embed = discord.Embed(title= game_name, url=f"https://store.steampowered.com/app/{appid}", color=discord.Color.red())
    embed.set_image(url = thumbnail)
    

    if original_price is None:
        embed.description = "This game is Free or Unreleased"

    elif discount:
        embed.add_field(name="Original", value=f"~~{original_price}~~")
        embed.add_field(name="Now", value=f"**{discounted_price}**")
        embed.add_field(name="Discount", value=f"-{discount}%")
    else: 
        embed.add_field(name="Price", value=f"**{original_price}**")

    embed.set_footer(text="Steam • PH pricing")
    
    await interaction.followup.send(embed=embed)
    
@price.autocomplete("game")
async def game_autocomplete(interaction: discord.Interaction, current: str):
    return [app_commands.Choice(name=n[:100], value=n[:100]) for n in search(current)] 


bot.run(token, log_handler=handler, log_level=logging.DEBUG)