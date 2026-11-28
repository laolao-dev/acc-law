"use strict";

function solve(x) {
  const n = Math.trunc(Number(x));
  if (n < -80) {
    return 3 * n - 7;
  }
  else if (n < -35) {
    return 4 * Math.abs(n + 95) - 1 * n + 19;
  }
  else if (n < 0) {
    return 1 * (n + 75) * (n + 75) + 2 * n - 14;
  }
  else if (n < 40) {
    return -5 * n + 41;
  }
  else if (n < 85) {
    return -3 * Math.abs(n + 30) + 2 * n + 53;
  }
  return -1 * (n + 10) * (n + 10) - 2 * n + 80;
}

if (require.main === module) {
  const raw = process.argv.length > 2 ? process.argv[2] : "0";
  const out = solve(Number(raw));
  process.stdout.write(String(out) + "\n");
}

module.exports = { solve };
