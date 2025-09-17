// verify_scaffoldcoin.cjs
const path = require('path');
require('dotenv').config({ path: path.resolve(__dirname, '../../../.env'), debug: true });
const { ethers } = require('ethers');
const fs = require('fs');

// ---------------------------
// ENV & CONFIG
// ---------------------------
const POLYGON_RPC_URL = process.env.POLYGON_RPC_URL;
if (!POLYGON_RPC_URL) {
    console.error('❌ POLYGON_RPC_URL not set. Exiting.');
    process.exit(1);
}

const OWNER_ADDRESS = process.env.OWNER_ADDRESS || process.env.ACCOUNT_ADDRESS;
if (!OWNER_ADDRESS) {
    console.error('❌ OWNER_ADDRESS or ACCOUNT_ADDRESS not set in .env. Exiting.');
    process.exit(1);
}

const PRIVATE_KEY = process.env.PRIVATE_KEY;
if (!PRIVATE_KEY) {
    console.error('❌ PRIVATE_KEY not set in .env. Exiting.');
    process.exit(1);
}

console.log(`✅ Using OWNER_ADDRESS: ${OWNER_ADDRESS}`);

// ---------------------------
// DEPLOYMENT JSON PATH
// ---------------------------
const DEPLOYMENT_JSON_PATH = path.resolve(__dirname, '../../../deployment_records/per_contract/ScaffoldCoin_deployment.json');
if (!fs.existsSync(DEPLOYMENT_JSON_PATH)) {
    console.error(`❌ Deployment JSON not found at ${DEPLOYMENT_JSON_PATH}`);
    process.exit(1);
}

let deploymentData;
try {
    deploymentData = JSON.parse(fs.readFileSync(DEPLOYMENT_JSON_PATH, 'utf8'));
} catch (err) {
    console.error(`❌ Failed to read or parse deployment JSON: ${err.message}`);
    process.exit(1);
}

const { address: CONTRACT_ADDRESS, abi } = deploymentData || {};
if (!CONTRACT_ADDRESS || !abi) {
    console.error('❌ Deployment JSON missing address or abi. Exiting.');
    process.exit(1);
}

// ---------------------------
// PROVIDER & WALLET
// ---------------------------
const provider = new ethers.JsonRpcProvider(POLYGON_RPC_URL);
const wallet = new ethers.Wallet(PRIVATE_KEY, provider);
const contract = new ethers.Contract(CONTRACT_ADDRESS, abi, wallet);

console.log(`✅ Connected to contract at ${CONTRACT_ADDRESS}`);

// ---------------------------
// HELPER: ERC20 CHECK & TINY TRANSFER
// ---------------------------
async function scaffoldcoinCheck() {
    try {
        const checklist = {};

        // Basic contract info
        const name = await contract.name();
        const symbol = await contract.symbol();
        const decimals = await contract.decimals();
        const totalSupply = await contract.totalSupply();

        console.log(`\nℹ️ Name: ${name}`);
        console.log(`ℹ️ Symbol: ${symbol}`);
        console.log(`ℹ️ Decimals: ${decimals}`);
        console.log(`ℹ️ Total Supply: ${totalSupply.toString()}`);

        // ---------------------------
        // Detect ERC20 functions via ABI interface (ethers v6 compatible)
        const iface = new ethers.Interface(abi);
        const onChainFunctions = iface.fragments
            .filter(f => f.type === "function")
            .map(f => f.name);

        const erc20Funcs = ['totalSupply', 'balanceOf', 'transfer', 'allowance', 'approve', 'transferFrom', 'mint'];
        erc20Funcs.forEach(fn => {
            if (!onChainFunctions.includes(fn)) {
                if (fn === 'mint') {
                    checklist[fn] = '⚠️ Fixed supply token — mint() not needed';
                } else {
                    checklist[fn] = '❌ Missing';
                }
            } else {
                checklist[fn] = '✅ Exists';
            }
        });

        // ---------------------------
        // Optional: simulate transfer/approve calls
        if (onChainFunctions.includes('transfer')) {
            try {
                await contract.callStatic.transfer(OWNER_ADDRESS, 1n);
                checklist['transferSimulation'] = '✅ Pass';
            } catch (err) {
                checklist['transferSimulation'] = `⚠️ Fail (${err.message})`;
            }
        }

        if (onChainFunctions.includes('approve')) {
            try {
                await contract.callStatic.approve(OWNER_ADDRESS, 1n);
                checklist['approveSimulation'] = '✅ Pass';
            } catch (err) {
                checklist['approveSimulation'] = `⚠️ Fail (${err.message})`;
            }
        }

        if (onChainFunctions.includes('transferFrom')) {
            try {
                await contract.callStatic.transferFrom(OWNER_ADDRESS, OWNER_ADDRESS, 1n);
                checklist['transferFromSimulation'] = '✅ Pass';
            } catch (err) {
                checklist['transferFromSimulation'] = `⚠️ Fail (${err.message})`;
            }
        }

        // ---------------------------
        // TINY TRANSFER TEST (guarded by balance check)
        const ownerBalance = await contract.balanceOf(OWNER_ADDRESS);
        if (ownerBalance > 0n) {
            console.log('\n💡 Running tiny transfer test (1 token) to OWNER_ADDRESS...');
            try {
                const tx = await contract.transfer(OWNER_ADDRESS, 1n);
                console.log(`📤 Transaction sent: ${tx.hash}`);
                await tx.wait();
                console.log('✅ Tiny transfer confirmed on-chain');
            } catch (err) {
                console.warn(`⚠️ Tiny transfer failed: ${err.message}`);
            }
        } else {
            console.log('\n⚠️ Skipping tiny transfer test — OWNER_ADDRESS has 0 balance');
        }

        // ---------------------------
        // Display checklist
        console.log('\n✅ ScaffoldCoin ERC20 Checklist & Simulations:');
        for (const [key, val] of Object.entries(checklist)) {
            console.log(`- ${key}: ${val}`);
        }

        console.log('\n✅ ERC20 sanity check + (optional) tiny transfer completed successfully.\n');

    } catch (err) {
        console.error('❌ Error during ScaffoldCoin check:', err);
    }
}

// ---------------------------
// RUN CHECK
// ---------------------------
(async () => {
    await scaffoldcoinCheck();
})();
