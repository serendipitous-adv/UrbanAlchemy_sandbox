# features/rewards/__init__.py

player_rewards = {}

def add_reward(user_id: str, amount: float):
    """Add a reward to a user."""
    global player_rewards
    player_rewards[user_id] = player_rewards.get(user_id, 0.0) + amount
    return player_rewards[user_id]

def get_reward(user_id: str) -> float:
    """Get total rewards for a user."""
    return player_rewards.get(user_id, 0.0)

def reset_rewards():
    """Reset all rewards (testing only)."""
    global player_rewards
    player_rewards = {}

# Import reactions from the top-level features folder
from features import reactions
