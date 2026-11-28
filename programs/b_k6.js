"use strict";

function solve(events) {
  const input = String(events);
  let state = 0;
  let count = 0;
  for (let i = 0; i < input.length; i += 1) {
    const ch = input[i];
    switch (state) {
      case 0:
        if (ch === "a") {
          state = 1;
          count += 1;
        }
        else if (ch === "b") {
          state = 1;
          count += 2;
        }
        else if (ch === "c") {
          state = 5;
          count -= 1;
        }
        break;
      case 1:
        if (ch === "a") {
          state = 2;
          count += 2;
        }
        else if (ch === "b") {
          state = 3;
          count += 0;
        }
        else if (ch === "c") {
          state = 0;
          count += 2;
        }
        break;
      case 2:
        if (ch === "a") {
          state = 3;
          count += 3;
        }
        else if (ch === "b") {
          state = 5;
          count += 4;
        }
        else if (ch === "c") {
          state = 1;
          count += 4;
        }
        break;
      case 3:
        if (ch === "a") {
          state = 4;
          count += 4;
        }
        else if (ch === "b") {
          state = 1;
          count -= 1;
        }
        else if (ch === "c") {
          state = 2;
          count -= 1;
        }
        break;
      case 4:
        if (ch === "a") {
          state = 5;
          count += 5;
        }
        else if (ch === "b") {
          state = 3;
          count += 6;
        }
        else if (ch === "c") {
          state = 3;
          count += 2;
        }
        break;
      case 5:
        if (ch === "a") {
          state = 0;
          count += 6;
        }
        else if (ch === "b") {
          state = 5;
          count -= 2;
        }
        else if (ch === "c") {
          state = 4;
          count += 4;
        }
        break;
      default:
        break;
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
