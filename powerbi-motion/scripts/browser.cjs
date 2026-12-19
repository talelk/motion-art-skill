// Opens Chrome for the preview checker and the recorder, on any system.
// playwright-core comes from the folder in PLAYWRIGHT_FROM, the one that has node_modules. CHROME names another browser file, CHROME_ARGS adds switches.
'use strict';
const path = require('node:path'), { createRequire } = require('node:module'), { pathToFileURL } = require('node:url');
exports.launch = () => {
  let chromium;
  try { ({ chromium } = createRequire(path.resolve(process.env.PLAYWRIGHT_FROM || process.cwd(), 'x.js'))('playwright-core')); }
  catch { throw Error('playwright-core not found. Run "npm install playwright-core" in a folder and set PLAYWRIGHT_FROM to it'); }
  const args = (process.env.CHROME_ARGS || '').split(' ').filter(Boolean);
  return chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME, args } : { channel: 'chrome', args });
};
exports.address = file => pathToFileURL(path.resolve(file)).href;
