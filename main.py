import os
import re
from typing import Optional

import discord
from dotenv import load_dotenv
import requests


SPOTIFY_PATTERN = re.compile(r"https?://(?:open\.)?spotify\.com/[^\s<>()]+", re.IGNORECASE)
APPLE_MUSIC_PATTERN = re.compile(
	r"https?://(?:music\.)?apple\.com/[^\s<>()]+|https?://(?:open\.)?music\.apple\.com/[^\s<>()]+",
	re.IGNORECASE,
)


def extract_supported_link(message_content: str) -> Optional[str]:
	spotify_match = SPOTIFY_PATTERN.search(message_content)
	if spotify_match:
		return spotify_match.group(0)

	apple_music_match = APPLE_MUSIC_PATTERN.search(message_content)
	if apple_music_match:
		return apple_music_match.group(0)

	return None


def convert_to_universal_link(original_link: str) -> str:
	response = requests.post(
		"https://squigly.link/api/create",
		json={"url": original_link},
		timeout=10,
	)
	response.raise_for_status()
	new_url = "https://squigly.link" + response.json()["url"]
	return new_url


intents = discord.Intents.default()
intents.message_content = True

bot = discord.Client(intents=intents)


@bot.event
async def on_ready() -> None:
	print(f"Logged in as {bot.user}")


@bot.event
async def on_message(message: discord.Message) -> None:
	if message.author.bot:
		return

	supported_link = extract_supported_link(message.content)
	if supported_link is None:
		return

	universal_link = convert_to_universal_link(supported_link)
	await message.reply(universal_link, mention_author=False)


def main() -> None:
	load_dotenv()

	token = os.environ.get("DISCORD_BOT_TOKEN")
	if not token:
		raise RuntimeError("DISCORD_BOT_TOKEN is not set")

	bot.run(token)


if __name__ == "__main__":
	main()
