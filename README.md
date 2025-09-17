# UrbanAlchemy Sandbox
#
# UrbanAlchemy Sandbox is a hybrid Python and JavaScript project for blockchain interaction, bot automation, microquests, and project utilities.
#
# Folder Structure:
#
# address_fixr.py
# backup.py
# bot.py
# broom.py
# bytecode_verifier.py
# contract_verification.py
# deployment_record.py
# deployment_verification.py
# features/
#   __init__.py
#   blockchain/
#     __init__.py
#     contracts/
#       Example.sol
#       ScaffoldCoin.sol
#     debug_compile.py
#     polygon.py
#     polygon_test.py
#     scripts/
#       compile_scaffoldcoin.py
#       deploy_scaffoldcoin.py
#     verify_bytecode_helper.py
#     zip_project.py
#   commands/
#     __init__.py
#     balance.py
#     submit.py
#     withdraw.py
#   microquests/
#     __init__.py
#     data.py
#     loader.py
#   reactions.py
#   rewards/
#     __init__.py
#     rewards.py
#   updater.py
# features/blockchain/scripts/
#   contract_helper.cjs       - unified helper: read_state, mint, transfer
#   read_state.cjs            - minimal read_state example
# MyTokenABI.json             - contract ABI file
# print_file_heatmap.py
# print_file_tree.py
# test.py
# tests/
#   __init__.py
#   helpers.py
#   mock_blockchain.py
#   print_file_tree.py
#   test_amoy.py
#   test_feature_template.py
#   test_microquests.py
#   test_private_threads.py
#   test_reactions.py
#   test_rewards.py
#   test_submit.py
#   test_withdraw.py
# to_do.py
#
# JS Helper Setup:
#
# contract_helper.cjs – unified Node.js helper supporting read_state, mint, transfer.
# read_state.cjs – minimal example to read contract state.
# MyTokenABI.json – contains the compiled contract ABI.
#
# Legacy JS scripts (provider.js, contract.js, mint.js, transfer.js) are deprecated and can be deleted.
#
# Environment Configuration:
#
# Create a .env file at the project root:
#
# DISCORD_TOKEN=your_discord_bot_token
# POLYGON_RPC_URL=https://polygon-amoy.g.alchemy.com/v2/your_key
# PRIVATE_KEY=your_wallet_private_key
# CHAIN_ID=80002
# ACCOUNT_ADDRESS=your_account_address
# CONTRACT_ADDRESS=your_contract_address
#
# The JS helper loads these automatically via dotenv.
#
# Getting Started:
#
# 1. Set up Python virtual environment:
# python -m venv .venv_new
#
# 2. Activate and install dependencies:
# .venv_new\Scripts\activate
# pip install -r requirements.txt
#
# 3. Run JS helpers:
# node features/blockchain/scripts/contract_helper.cjs read_state
# node features/blockchain/scripts/contract_helper.cjs mint
# node features/blockchain/scripts/contract_helper.cjs transfer
#
# 4. Run Python scripts:
# python features/blockchain/scripts/deploy_scaffoldcoin.py
#
# 5. Run tests:
# python -m unittest discover tests
#
# Notes:
#
# - Ensure MyTokenABI.json is up-to-date with compiled contract.
# - Use contract_helper.cjs as the single source of truth for blockchain interactions.
# - Keep .env secure; do not commit secrets.
# - Legacy JS helpers are obsolete.
#
# Next Steps:
#
# - Expand unified JS helper functionality.
# - Clean up deprecated scripts.
# - Automate ABI updates from Solidity compilation.
