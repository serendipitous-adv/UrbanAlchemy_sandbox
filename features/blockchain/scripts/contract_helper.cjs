// features/blockchain/scripts/contract_helper.cjs
const fs = require("fs");
const path = require("path");
const { ethers } = require("ethers");

// ==== Load Environment Variables from project root ====
const envPath = path.join(__dirname, "..", "..", "..", ".env"); // three levels up, points to project root
if (!fs.existsSync(envPath)) {
  console.error(`❌ .env file not found at ${envPath}`);
  process.exit(1);
}
require("dotenv").config({ path: envPath });

// ==== Debug: confirm environment variables loaded ====
console.log("ENV TEST: CONTRACT_ADDRESS =", process.env.CONTRACT_ADDRESS);
console.log("ENV TEST: PRIVATE_KEY =", process.env.PRIVATE_KEY ? "[SET]" : "[UNSET]");
console.log("ENV TEST: RPC_URL =", process.env.POLYGON_RPC_URL || process.env.RPC_URL);

// ==== Contract Config ====
const CONTRACT_ADDRESS = process.env.CONTRACT_ADDRESS;
const PRIVATE_KEY = process.env.PRIVATE_KEY;
const RPC_URL = process.env.POLYGON_RPC_URL || process.env.RPC_URL;


// ==== Validate Environment Variables ====
if (!CONTRACT_ADDRESS) {
  console.error("❌ CONTRACT_ADDRESS not set in .env or environment variables.");
  console.error("Please add CONTRACT_ADDRESS=0xYourAddressHere to your .env file.");
  process.exit(1);
}

if (!PRIVATE_KEY) {
  console.error("❌ PRIVATE_KEY not set in .env or environment variables.");
  console.error("Please add BOT_PRIVATE_KEY=yourPrivateKeyHere to your .env file.");
  process.exit(1);
}

if (!RPC_URL) {
  console.error("❌ RPC_URL or POLYGON_RPC_URL not set in .env or environment variables.");
  console.error("Please add RPC_URL=https://your.node.url or POLYGON_RPC_URL=... to your .env file.");
  process.exit(1);
}

// ==== Paths & Contract ABI ====
const ABI_PATH = path.resolve(__dirname, "../MyTokenABI.json");
let CONTRACT_ABI = [];

try {
  CONTRACT_ABI = JSON.parse(fs.readFileSync(ABI_PATH, "utf8"));
  console.log("✅ ABI loaded from", ABI_PATH);
} catch (err) {
  console.error("❌ Failed to load ABI:", err.message);
  process.exit(1);
}

console.log("Resolved ABI path:", ABI_PATH);

// ==== Provider & Wallet ====
const provider = new ethers.JsonRpcProvider(RPC_URL);

let wallet;
try {
  wallet = new ethers.Wallet(PRIVATE_KEY, provider);
} catch (err) {
  console.error("❌ Invalid private key:", err.message);
  process.exit(1);
}

const contract = new ethers.Contract(CONTRACT_ADDRESS, CONTRACT_ABI, wallet);

// ==== Contract Functions ====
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
