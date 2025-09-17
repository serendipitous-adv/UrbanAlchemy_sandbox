// features/blockchain/scripts/contract_helper.cjs
const fs = require("fs");
const path = require("path");
const { ethers } = require("ethers");
require("dotenv").config();

// ==== Paths & Config ====
const ABI_PATH = path.resolve(__dirname, "../../../MyTokenABI.json"); // root ABI
let CONTRACT_ABI = [];

try {
  CONTRACT_ABI = JSON.parse(fs.readFileSync(ABI_PATH, "utf8"));
  console.log("ABI loaded from", ABI_PATH);
} catch (err) {
  console.error("Failed to load ABI:", err.message);
  process.exit(1);
}

const CONTRACT_ADDRESS = process.env.CONTRACT_ADDRESS;
const PRIVATE_KEY = process.env.PRIVATE_KEY;
const RPC_URL = process.env.POLYGON_RPC_URL || process.env.RPC_URL;

// ==== Provider & Wallet ====
const provider = new ethers.JsonRpcProvider(RPC_URL);
const wallet = new ethers.Wallet(PRIVATE_KEY, provider);
const contract = new ethers.Contract(CONTRACT_ADDRESS, CONTRACT_ABI, wallet);

// ==== Functions ====
async function read_state() {
  try {
    const owner = await contract.owner();
    console.log("Contract owner:", owner);
  } catch (err) {
    console.error("Failed to read contract state:", err);
  }
}

async function mint(to, amount) {
  try {
    const tx = await contract.mint(to, amount);
    console.log("Mint transaction hash:", tx.hash);
    await tx.wait();
    console.log("Mint completed");
  } catch (err) {
    console.error("Mint failed:", err);
  }
}

async function transfer(to, amount) {
  try {
    const tx = await contract.transfer(to, amount);
    console.log("Transfer transaction hash:", tx.hash);
    await tx.wait();
    console.log("Transfer completed");
  } catch (err) {
    console.error("Transfer failed:", err);
  }
}

// ==== CLI Handling ====
const [,, command, ...args] = process.argv;

(async () => {
  switch (command) {
    case "read_state":
      await read_state();
      break;
    case "mint":
      await mint(args[0], args[1]);
      break;
    case "transfer":
      await transfer(args[0], args[1]);
      break;
    default:
      console.log("Usage: node contract_helper.cjs [read_state|mint|transfer] [args]");
  }
})();
