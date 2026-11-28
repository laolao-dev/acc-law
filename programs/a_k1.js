"use strict";

function solve(x) {
  const n = Math.trunc(Number(x));
  return 3 * n - 7;
}

if (require.main === module) {
  const raw = process.argv.length > 2 ? process.argv[2] : "0";
  const out = solve(Number(raw));
  process.stdout.write(String(out) + "\n");
}

module.exports = { solve };
