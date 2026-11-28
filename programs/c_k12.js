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
  if (cur.indexOf("!") !== -1) {
    cur = cur.split("!").join("") + " [bang]";
  }
  if (cur.length > 0) {
    const parts = cur.split(" ");
    for (let i = 0; i < parts.length; i += 1) {
      const tok = parts[i];
      if (tok.length >= 2 && tok[0] === "~") {
        let rev = "~";
        for (let j = tok.length - 1; j >= 1; j -= 1) {
          rev += tok[j];
        }
        parts[i] = rev;
      }
    }
    cur = parts.join(" ");
  }
  while (cur.indexOf("//") !== -1) {
    cur = cur.split("//").join("/");
  }
  if (cur.length > 0) {
    const parts = cur.split(" ");
    for (let i = 0; i < parts.length; i += 1) {
      const tok = parts[i];
      const atIdx = tok.indexOf("@");
      if (atIdx !== -1) {
        let tail = "";
        for (let j = atIdx + 1; j < tok.length; j += 1) {
          const code = tok.charCodeAt(j);
          tail += code >= 65 && code <= 90 ? String.fromCharCode(code + 32) : tok[j];
        }
        parts[i] = tok.slice(0, atIdx + 1) + tail;
      }
    }
    cur = parts.join(" ");
  }
  while (cur.indexOf("()") !== -1) {
    cur = cur.split("()").join("");
  }
  while (cur.startsWith(" ")) {
    cur = cur.slice(1);
  }
  while (cur.endsWith(" ")) {
    cur = cur.slice(0, -1);
  }
  if (cur === "") {
    cur = "<empty>";
  } else if (cur.length > 48) {
    cur = cur.slice(0, 45) + "...";
  }
  return cur;
}

if (require.main === module) {
  const raw = process.argv.length > 2 ? process.argv[2] : "";
  const out = solve(raw);
  process.stdout.write(JSON.stringify(out) + "\n");
}

module.exports = { solve };
