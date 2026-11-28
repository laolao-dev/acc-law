"use strict";

function solve(x) {
  const n = Math.trunc(Number(x));
  if (n < -25) {
    return 3 * n - 7;
  }
  else if (n < 30) {
    return 4 * Math.abs(n + 95) - 1 * n + 19;
  }
  return 1 * (n + 75) * (n + 75) + 2 * n - 14;
}

if (require.main === module) {
  const raw = process.argv.length > 2 ? process.argv[2] : "0";
  const out = solve(Number(raw));
  process.stdout.write(String(out) + "\n");
}

module.exports = { solve };
