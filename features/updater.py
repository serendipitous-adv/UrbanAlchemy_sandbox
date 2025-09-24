# updater.py
"""
Microquest Updater

Responsibilities:
- Periodically post or update the current microquest in #microquest-board
- Avoid repeating the same microquest consecutively
- Maintain reactions on the message
- Cache channels for efficiency
- Handle errors gracefully without crashing the loop
"""

import asyncio
import discord
import random
import traceback
from .microquests.data import MICROQUEST_TEMPLATES, CURRENT_MICROQUEST

# ----------------------------
# CONFIG
# ----------------------------
UPDATE_INTERVAL_SECONDS = 180  # Update every 3 minutes
MICROQUEST_CHANNEL_NAME = "microquest-board"

# ----------------------------
# MAIN LOOP
# ----------------------------
async def periodic_updater(client: discord.Client, current_mq_message_ref):
    """
    Periodically updates the microquest message in #microquest-board.

    Args:
        client: Discord bot_test client
        current_mq_message_ref: single-element list holding the last posted Message object.
    """
    global CURRENT_MICROQUEST
    await client.wait_until_ready()  # Ensure bot_test is fully connected

    # Cache channels per guild to avoid repeated lookups
    guild_channel_cache = {}

    last_mq_id = None  # Track last posted microquest ID to avoid immediate repetition

    while not client.is_closed():
        try:
            # 1️⃣ Skip iteration if no microquests are loaded
            if not MICROQUEST_TEMPLATES:
                print("[INFO] No microquests loaded. Sleeping...")
                await asyncio.sleep(UPDATE_INTERVAL_SECONDS)
                continue

            # 2️⃣ Pick a new microquest, avoiding immediate repetition
            available_choices = [mq for mq in MICROQUEST_TEMPLATES if mq["id"] != last_mq_id]
            microquest = random.choice(available_choices) if available_choices else random.choice(MICROQUEST_TEMPLATES)
            CURRENT_MICROQUEST = microquest
            last_mq_id = microquest["id"]

            # 3️⃣ Iterate over all connected guilds
            for guild in client.guilds:
                # Cache the channel object
                if guild.id not in guild_channel_cache:
                    channel = discord.utils.get(guild.text_channels, name=MICROQUEST_CHANNEL_NAME)
                    if channel:
                        guild_channel_cache[guild.id] = channel
                    else:
                        print(f"[WARN] Microquest channel not found in guild {guild.name}.")
                        continue

                channel = guild_channel_cache[guild.id]

                # 4️⃣ Prepare the microquest message content
                content = (
                    f"🎯 **Microquest Available!**\n"
                    f"React with {microquest.get('emoji', '❔')} to sign up!\n"
                    f"**{microquest.get('id', 'Unknown')}**\n"
                    f"{microquest.get('task', 'No task provided.')}"
                )

                # 5️⃣ Send a new message if none exists, else edit the existing one
                if current_mq_message_ref[0] is None:
                    current_mq_message_ref[0] = await channel.send(content)
                    # Add default reactions
                    for r in ["✅", "❌", "⚔️"]:
                        await current_mq_message_ref[0].add_reaction(r)
                else:
                    try:
                        await current_mq_message_ref[0].edit(content=content)
                    except discord.NotFound:
                        # If the message was deleted, send a new one
                        print("[WARN] Previous microquest message not found, posting a new one.")
                        current_mq_message_ref[0] = await channel.send(content)
                        for r in ["✅", "❌", "⚔️"]:
                            await current_mq_message_ref[0].add_reaction(r)

        except asyncio.CancelledError:
            # Allows clean shutdown if the loop is cancelled
            print("[INFO] Microquest updater cancelled. Exiting loop.")
            break

        except Exception:
            # Catch-all for unexpected errors
            print("[ERROR] Exception in microquest updater:")
            traceback.print_exc()

        # 6️⃣ Wait before the next update
        await asyncio.sleep(UPDATE_INTERVAL_SECONDS)
