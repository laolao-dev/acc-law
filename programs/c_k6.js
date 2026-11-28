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
  if (cur.length > 0) {
    const parts = cur.split(" ");
    for (let i = 0; i < parts.length; i += 1) {
      const tok = parts[i];
      if (tok.length > 0) {
        let digitsOnly = true;
        for (let j = 0; j < tok.length; j += 1) {
          const code = tok.charCodeAt(j);
          if (code < 48 || code > 57) {
            digitsOnly = false;
            break;
          }
        }
        if (digitsOnly) {
          let p = 0;
          while (p < tok.length && tok[p] === "0") {
            p += 1;
          }
          parts[i] = "#" + (p === tok.length ? "0" : tok.slice(p));
        }
      }
    }
    cur = parts.join(" ");
  }
  {
    let out = "";
    let runChar = "";
    let runLen = 0;
    for (let i = 0; i < cur.length; i += 1) {
      const ch = cur[i];
      const code = ch.charCodeAt(0);
      const isLower = code >= 97 && code <= 122;
      if (isLower && ch === runChar) {
        runLen += 1;
        if (runLen <= 2) {
          out += ch;
        }
      } else {
        runChar = isLower ? ch : "";
        runLen = isLower ? 1 : 0;
        out += ch;
      }
    }
    cur = out;
  }
  if (cur.length > 0) {
    const parts = cur.split(" ");
    for (let i = 0; i < parts.length; i += 1) {
      if (parts[i] === "true") {
        parts[i] = "yes";
      } else if (parts[i] === "yes") {
        parts[i] = "true";
      }
    }
    cur = parts.join(" ");
  }
  return cur;
}

if (require.main === module) {
  const raw = process.argv.length > 2 ? process.argv[2] : "";
  const out = solve(raw);
  process.stdout.write(JSON.stringify(out) + "\n");
}

module.exports = { solve };
