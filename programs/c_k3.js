"use strict";

function solve(text) {
  let cur = String(text);
  {
    let buf = "";
    let prevSpace = false;
    for (let i = 0; i < cur.length; i += 1) {
      const ch = cur[i];
      if (ch === " ") {
        if (!prevSpace) {
          buf += " ";
        }
        prevSpace = true;
      } else {
        buf += ch;
        prevSpace = false;
      }
    }
    if (buf.startsWith(" ")) {
      buf = buf.slice(1);
    }
    if (buf.endsWith(" ")) {
      buf = buf.slice(0, -1);
    }
    cur = buf;
  }
  cur = cur.split("->").join(":").split("<-").join("=");
  if (cur.length >= 2 && cur.startsWith("[") && cur.endsWith("]")) {
    cur = "tag:" + cur.slice(1, -1);
  }
  return cur;
}

if (require.main === module) {
  const raw = process.argv.length > 2 ? process.argv[2] : "";
  const out = solve(raw);
  process.stdout.write(JSON.stringify(out) + "\n");
}

module.exports = { solve };
