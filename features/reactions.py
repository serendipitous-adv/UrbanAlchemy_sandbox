# reactions.py
import discord
from .microquests.data import CURRENT_MICROQUEST

async def handle_reaction(client: discord.Client, reaction: discord.Reaction, user: discord.Member):
    if user.bot or CURRENT_MICROQUEST is None:
        return
    if str(reaction.emoji) != CURRENT_MICROQUEST["emoji"]:
        return

    thread_name = f"{user.display_name}-{CURRENT_MICROQUEST['id']}"
    try:
        thread = await reaction.message.channel.create_thread(
            name=thread_name,
            type=discord.ChannelType.private_thread,
            invitable=True
        )
        await thread.add_user(user)
        await thread.send(
            f"**{CURRENT_MICROQUEST['id']}**\nTask: {CURRENT_MICROQUEST['task']}\nSigned up by: {user.display_name}"
        )
    except Exception as e:
        print(f"[ERROR] Reaction handler failed: {e}")
