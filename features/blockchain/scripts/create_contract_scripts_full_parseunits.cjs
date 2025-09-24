const fs = require("fs");
const path = require("path");

// Paths
const ABI_FILE = path.join(__dirname, "../MyTokenABI.json");
const SCRIPTS_DIR = __dirname;

console.log("Resolved ABI path:", ABI_FILE);

// Dummy ABI placeholder (replace with your compiled contract ABI if available)
const CONTRACT_ABI = [
  // Paste the compiled ABI array here or load dynamically
];

// Save ABI
fs.writeFileSync(ABI_FILE, JSON.stringify(CONTRACT_ABI, null, 2));
console.log("ABI saved to", ABI_FILE);

// List of helper scripts to create if missing
const helperFiles = [
  "provider.js",
  "contract.js",
  "read_state.js",
  "mint.js",
  "transfer.js"
];

helperFiles.forEach((file) => {
  const filePath = path.join(SCRIPTS_DIR, file);
  if (!fs.existsSync(filePath)) {
    fs.writeFileSync(filePath, `// ${file} helper placeholder\n`);
    console.log(`Created ${file}`);
  } else {
    console.log(`${file} already exists, skipping`);
  }
});

console.log("All scripts processed!");
