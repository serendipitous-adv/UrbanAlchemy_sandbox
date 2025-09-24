# features/reactions.py
import discord
from features.microquests.data import CURRENT_MICROQUEST
from features.rewards import add_reward, get_reward

def reward_for_action(user_id: str, amount: float):
    """Reward a user with the specified amount."""
    return add_reward(user_id, amount)

async def handle_reaction(client: discord.Client, reaction: discord.Reaction, user: discord.Member):
    """
    Handle a user reacting to a message for the current microquest.

    Steps:
    - Ignore reactions from bots or if there is no active microquest.
    - Check if the reaction emoji matches the CURRENT_MICROQUEST's assigned emoji.
    - Create a private thread for the user under the message where they reacted.
    - Add the reacting user to the thread.
    - Send a summary message in the thread including the microquest ID, task, and user.
    - Wrap the thread creation, user addition, and message sending in a try/except block to catch errors.

    Args:
        client (discord.Client): The Discord client instance.
        reaction (discord.Reaction): The reaction that was added.
        user (discord.Member): The member who added the reaction.
    """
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
            f"**{CURRENT_MICROQUEST['id']}**\n"
            f"Task: {CURRENT_MICROQUEST['task']}\n"
            f"Signed up by: {user.display_name}"
        )
    except Exception as e:
        print(f"[ERROR] Reaction handler failed: {e}")
