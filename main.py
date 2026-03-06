import asyncio
import json
import random

import discord
from discord.ext import commands

import glicko
import scryfall
import os

set_name = "ECL"

try:
    with open(f"jsons/{set_name}.json", "r") as f:
        cards = json.load(f)
except OSError:
    url = f"https://api.scryfall.com/cards/search?q=set%3A{set_name}"
    cards = [{"name": card["name"], "elo": 1500, "deviation": 350, "images": card["image_uris"]} for card in scryfall.fetch_cards(url)]
    with open(f"jsons/{set_name}.json", "w") as f:
        json.dump(cards, f)


TOKEN = os.environ['DISCORD_TOKEN']

intents = discord.Intents.default()
intents.message_content = True
intents.reactions = True

bot = commands.Bot(command_prefix="!", intents=intents)

def make_embeds(img1, img2):
    e1 = discord.Embed()
    e1.set_image(url=img1)

    e2 = discord.Embed()
    e2.set_image(url=img2)

    return [e1, e2]


@bot.command()
async def choose(ctx):

    user = ctx.author

    while True:
        with open(f"jsons/{set_name}.json", "r") as f:
            unsorted_cards = json.load(f)
        sorted_cards = sorted(unsorted_cards, key=lambda x: x["deviation"]+random.random(), reverse=True)
        deviations = (sorted_cards[0]["deviation"], sorted_cards[1]["deviation"])
        ratings = (sorted_cards[0]["elo"], sorted_cards[1]["elo"])
        images = (sorted_cards[0]["images"], sorted_cards[1]["images"])
        sorted_cards[0]["deviation"] = glicko.rd_prime(deviations[0], deviations[1], ratings[0], ratings[1])
        sorted_cards[1]["deviation"] = glicko.rd_prime(deviations[1], deviations[0], ratings[1], ratings[0])

        with open(f"jsons/{set_name}.json", "w") as f:
            json.dump(sorted_cards, f)

        img1, img2 = (images[0]["normal"], images[1]["normal"])
        embeds = make_embeds(img1, img2)

        message = await ctx.send(embeds=embeds)
        await message.add_reaction("1️⃣")
        await message.add_reaction("2️⃣")

        def check(reaction, reactor):
            return (
                reactor == user
                and reaction.message.id == message.id
                and str(reaction.emoji) in ("1️⃣", "2️⃣")
            )

        try:
            reaction, reactor = await bot.wait_for(
                "reaction_add",
                timeout=300,
                check=check
            )
        except asyncio.TimeoutError:
            await message.clear_reactions()
            break

        if str(reaction.emoji) == "1️⃣":
            s = 1
        else:
            s = 0

        sorted_cards[0]["elo"] = glicko.r_prime(deviations[0], deviations[1], ratings[0], ratings[1], s)
        sorted_cards[1]["elo"] = glicko.r_prime(deviations[1], deviations[0], ratings[1], ratings[0], 1-s)

        with open(f"jsons/{set_name}.json", "w") as f:
            json.dump(sorted_cards, f)

        await message.delete()


@bot.command()
async def rankings(ctx):
    message = ""
    with open(f"jsons/{set_name}.json", "r") as f:
        unsorted_cards = json.load(f)
    sorted_cards = sorted(unsorted_cards, key=lambda x: x["elo"] + random.random(), reverse=True)
    for i in sorted_cards:
        if len(message) < 1500:
            message += f"{i['name']} {i['elo']}\n"
        else:
            break

    await ctx.send(message)


bot.run(TOKEN)
