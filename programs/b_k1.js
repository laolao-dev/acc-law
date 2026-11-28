"use strict";

function solve(events) {
  const input = String(events);
  let state = 0;
  let count = 0;
  for (let i = 0; i < input.length; i += 1) {
    const ch = input[i];
    if (ch === "a") {
      count += 1;
    } else if (ch === "b") {
      count += 2;
    } else if (ch === "c") {
      count -= 1;
    }
  }
  return { state, count };
}

if (require.main === module) {
  const raw = process.argv.length > 2 ? process.argv[2] : "";
  const out = solve(raw);
  process.stdout.write(JSON.stringify(out) + "\n");
}

module.exports = { solve };
