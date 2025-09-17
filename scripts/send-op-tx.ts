import { ethers } from "ethers";
import * as dotenv from "dotenv";
dotenv.config();

const POLYGON_RPC_URL = process.env.POLYGON_RPC_URL!;
const PRIVATE_KEY = process.env.PRIVATE_KEY!;

// Contract info
const CONTRACT_ADDRESS = "0xYourDeployedContractAddressHere";
const CONTRACT_ABI = require("../artifacts/contracts/ScaffoldCoin.sol/ScaffoldToken.json").abi;

const provider = new ethers.JsonRpcProvider(POLYGON_RPC_URL);
const wallet = new ethers.Wallet(PRIVATE_KEY, provider);
const contract = new ethers.Contract(CONTRACT_ADDRESS, CONTRACT_ABI, wallet);

async function main() {
    console.log("Sending transaction...");

    // Example: calling a function, e.g., mint()
    const tx = await contract.mint(wallet.address, 1000);
    console.log("Transaction sent, waiting for confirmation...");

    const receipt = await tx.wait();
    console.log("Transaction confirmed:", receipt.transactionHash);
}

main().catch((err) => {
    console.error(err);
    process.exit(1);
});
