import { ethers } from "ethers";
import * as dotenv from "dotenv";
dotenv.config();

// Load env vars
const POLYGON_RPC_URL = process.env.POLYGON_RPC_URL!;
const PRIVATE_KEY = process.env.PRIVATE_KEY!;

// Provider + wallet
const provider = new ethers.JsonRpcProvider(POLYGON_RPC_URL);
const wallet = new ethers.Wallet(PRIVATE_KEY, provider);

async function main() {
    console.log("Deploying contract...");

    // Example: read compiled JSON artifact
    const artifact = require("../artifacts/contracts/ScaffoldCoin.sol/ScaffoldToken.json");

    const factory = new ethers.ContractFactory(artifact.abi, artifact.bytecode, wallet);
    const contract = await factory.deploy();

    console.log("Waiting for deployment...");
    await contract.waitForDeployment();

    console.log(`Contract deployed to: ${contract.target}`);
}

main().catch((err) => {
    console.error(err);
    process.exit(1);
});
