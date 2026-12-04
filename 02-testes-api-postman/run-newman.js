#!/usr/bin/env node
/**
 * Newman runner with custom CookieJar that rejects all cookies.
 * Required because the AccessGuard API is stateless JWT but Spring Security
 * sets JSESSIONID cookies that interfere with subsequent requests.
 */

const newman = require('/home/igor/.nvm/versions/node/v24.20.0/lib/node_modules/newman');
const tough = require('/home/igor/.nvm/versions/node/v24.20.0/lib/node_modules/newman/node_modules/@postman/tough-cookie');
const { MemoryCookieStore } = require('/home/igor/.nvm/versions/node/v24.20.0/lib/node_modules/newman/node_modules/@postman/tough-cookie/lib/memstore');
const path = require('path');
const fs = require('fs');

// Create a custom store that rejects all cookies
class RejectStore extends MemoryCookieStore {
  constructor() {
    super();
  }

  findCookie(domain, path, key, cb) {
    cb(null, undefined);
  }

  findCookies(domain, path, allowSpecialUseDomain, cb) {
    cb(null, []);
  }

  putCookie(cookie, cb) {
    cb(null);
  }

  updateCookie(oldCookie, newCookie, cb) {
    cb(null);
  }
}

const cookieJar = new tough.CookieJar(new RejectStore());

// Load collection and environment from current directory
const collectionPath = path.join(__dirname, 'AccessGuard_Postman_Collection.json');
const environmentPath = path.join(__dirname, 'AccessGuard_Environment.json');

const collection = require(collectionPath);
const environment = require(environmentPath);

// Parse CLI arguments for reporter options
const args = process.argv.slice(2);
const reporters = ['cli'];
let htmlextraExport = null;

for (let i = 0; i < args.length; i++) {
  if (args[i] === '-r' || args[i] === '--reporters') {
    const reporterList = args[i + 1]?.split(',') || [];
    reporters.push(...reporterList.filter(r => r !== 'cli'));
  }
  if (args[i] === '--reporter-htmlextra-export') {
    htmlextraExport = args[i + 1];
  }
}

const options = {
  collection,
  environment,
  cookieJar,
  reporters
};

if (htmlextraExport) {
  options.reporter = {
    htmlextra: {
      export: path.resolve(__dirname, htmlextraExport)
    }
  };
}

newman.run(options, function (err, summary) {
  if (err) {
    console.error('Error:', err.message);
    process.exit(1);
  }
  console.log('\nCollection run complete!');
  console.log('Failures:', summary.run.failures.length);
  if (summary.run.failures.length > 0) {
    summary.run.failures.forEach(f => console.log(' -', f.error.message));
    process.exit(1);
  }
  process.exit(0);
});