"use strict";

function solve(x) {
  const n = Math.trunc(Number(x));
  if (n < -110) {
    return 3 * n - 7;
  }
  else if (n < -88) {
    return 4 * Math.abs(n + 95) - 1 * n + 19;
  }
  else if (n < -66) {
    return 1 * (n + 75) * (n + 75) + 2 * n - 14;
  }
  else if (n < -44) {
    return -5 * n + 41;
  }
  else if (n < -22) {
    return -3 * Math.abs(n + 30) + 2 * n + 53;
  }
  else if (n < 0) {
    return -1 * (n + 10) * (n + 10) - 2 * n + 80;
  }
  else if (n < 22) {
    return 7 * n - 11;
  }
  else if (n < 44) {
    return 5 * Math.abs(n - 33) - 2 * n - 29;
  }
  else if (n < 66) {
    return 1 * (n - 55) * (n - 55) - 3 * n + 62;
  }
  else if (n < 88) {
    return -4 * n + 105;
  }
  else if (n < 110) {
    return 6 * Math.abs(n - 99) + 1 * n - 47;
  }
  return 2 * (n - 115) * (n - 115) - 1 * n + 33;
}

if (require.main === module) {
  const raw = process.argv.length > 2 ? process.argv[2] : "0";
  const out = solve(Number(raw));
  process.stdout.write(String(out) + "\n");
}

module.exports = { solve };
