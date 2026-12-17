const fs = require('fs');
const path = require('path');

// Replace all .module.css files in @docusaurus with empty JS modules
const dir = path.join(process.cwd(), '../docs/node_modules/@docusaurus');
let count = 0;

function replaceFiles(dir) {
  const entries = fs.readdirSync(dir, { withFileTypes: true });
  for (const entry of entries) {
    const fullPath = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      replaceFiles(fullPath);
    } else if (entry.name.endsWith('.module.css')) {
      // Replace CSS content with empty JS module
      fs.writeFileSync(fullPath, 'module.exports = {};\n');
      count++;
    }
  }
}

replaceFiles(dir);
console.log(`Replaced ${count} .module.css files`);
