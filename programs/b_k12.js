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
          state = 11;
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
          state = 7;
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
          state = 9;
          count += 6;
        }
        else if (ch === "c") {
          state = 3;
          count += 2;
        }
        break;
      case 5:
        if (ch === "a") {
          state = 6;
          count += 6;
        }
        else if (ch === "b") {
          state = 11;
          count -= 2;
        }
        else if (ch === "c") {
          state = 4;
          count += 4;
        }
        break;
      case 6:
        if (ch === "a") {
          state = 7;
          count += 7;
        }
        else if (ch === "b") {
          state = 1;
          count += 8;
        }
        else if (ch === "c") {
          state = 5;
          count -= 1;
        }
        break;
      case 7:
        if (ch === "a") {
          state = 8;
          count += 8;
        }
        else if (ch === "b") {
          state = 3;
          count -= 3;
        }
        else if (ch === "c") {
          state = 6;
          count += 2;
        }
        break;
      case 8:
        if (ch === "a") {
          state = 9;
          count += 9;
        }
        else if (ch === "b") {
          state = 5;
          count += 10;
        }
        else if (ch === "c") {
          state = 7;
          count += 4;
        }
        break;
      case 9:
        if (ch === "a") {
          state = 10;
          count += 10;
        }
        else if (ch === "b") {
          state = 7;
          count -= 4;
        }
        else if (ch === "c") {
          state = 8;
          count -= 1;
        }
        break;
      case 10:
        if (ch === "a") {
          state = 11;
          count += 11;
        }
        else if (ch === "b") {
          state = 9;
          count += 12;
        }
        else if (ch === "c") {
          state = 9;
          count += 2;
        }
        break;
      case 11:
        if (ch === "a") {
          state = 0;
          count += 12;
        }
        else if (ch === "b") {
          state = 11;
          count -= 5;
        }
        else if (ch === "c") {
          state = 10;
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
