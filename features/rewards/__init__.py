from .rewards import rewards_manager

# Optional convenience functions to match old test imports
def add_reward(user_id, amount):
    rewards_manager.add_reward(user_id, amount)

def get_reward(user_id):
    return rewards_manager.get_reward(user_id)

def reset_rewards():
    rewards_manager.reset_rewards()

def load_rewards():
    rewards_manager.load_rewards()  # wrapper for tests

__all__ = [
    "rewards_manager",
    "add_reward",
    "get_reward",
    "reset_rewards",
    "load_rewards"
]
