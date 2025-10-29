"""Simple Discord bot using discord.py.

Usage:
 - Set environment variable DISCORD_TOKEN to your bot token.
 - Run: python newbot.py

This bot provides a couple of example commands (ping, echo) and
basic logging and error handling.
"""

from __future__ import annotations


import asyncio
import logging
import os
import sys
from typing import Optional

import discord
from discord.ext import commands

LOG = logging.getLogger("newbot")


def make_bot(prefix: str = "!") -> commands.Bot:
	intents = discord.Intents.default()
	# message_content intent is required to read message content for commands
	intents.message_content = True

	bot = commands.Bot(command_prefix=prefix, intents=intents, help_command=None)

	@bot.event
	async def on_ready() -> None:
		LOG.info("Logged in as %s (id=%s)", bot.user, bot.user.id)
		print(f"Bot is ready. Logged in as {bot.user} (id={bot.user.id})")

	@bot.command(name="ping")
	async def ping(ctx: commands.Context) -> None:
		"""Responds with Pong and the latency in ms."""
		latency_ms = round(bot.latency * 1000)
		await ctx.send(f"Pong! {latency_ms}ms")

	@bot.command(name="echo")
	async def echo(ctx: commands.Context, *, message: str) -> None:
		"""Repeats back the provided message."""
		# simple rate-limit: ignore empty messages
		if not message.strip():
			await ctx.send("(nothing to echo)")
			return
		await ctx.send(message)

	@bot.command(name="whoami")
	async def whoami(ctx: commands.Context) -> None:
		"""Tells the user their display name and id."""
		user = ctx.author
		await ctx.send(f"You are {user.display_name} (id={user.id})")

	@bot.event
	async def on_command_error(ctx: commands.Context, error: Exception) -> None:
		# Basic command error handling with friendly messages
		if isinstance(error, commands.MissingRequiredArgument):
			await ctx.send("Missing argument: ``%s``" % error.param)
			return
		if isinstance(error, commands.CommandNotFound):
			# ignore unknown commands to reduce noise
			return
		LOG.exception("Unhandled command error")
		await ctx.send("An error occurred while running the command.")

	return bot


def load_token() -> Optional[str]:
	"""Load the bot token from the DISCORD_TOKEN environment variable.

	For security, we avoid hard-coding the token. On Windows PowerShell you can set
	the token with:

		$env:DISCORD_TOKEN = 'your bot token here'

	Or set it via your CI / hosting environment.
	"""

	token = os.getenv("your bot token here")
	if token:
		return token.strip()

	# Optional: allow token via a file named token.txt (not recommended for production)
	try:
		here = os.path.dirname(__file__)
		token_path = os.path.join(here, "token.txt")
		if os.path.exists(token_path):
			with open(token_path, "r", encoding="utf-8") as fh:
				t = fh.read().strip()
				if t:
					LOG.warning("Loaded Discord token from token.txt — consider using environment variables instead")
					return t
	except Exception:
		LOG.exception("Failed trying to read token.txt")

	return None


async def main() -> int:
	logging.basicConfig(level=logging.INFO, stream=sys.stdout, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
	LOG.info("Starting newbot")

	token = load_token()
	if not token:
		LOG.error("No DISCORD_TOKEN found. Set the DISCORD_TOKEN environment variable and try again.")
		print("Error: missing DISCORD_TOKEN environment variable.")
		return 2

	bot = make_bot()

	try:
		await bot.start(token)
	except KeyboardInterrupt:
		LOG.info("Received shutdown (KeyboardInterrupt). Closing...")
		await bot.close()
	except Exception:
		LOG.exception("Bot failed to start")
		return 1

	return 0


if __name__ == "__main__":
	# Run the main coroutine
	try:
		raise SystemExit(asyncio.run(main()))
	except Exception:
		LOG.exception("Fatal error in main")
		raise
from
