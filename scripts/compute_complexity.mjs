import fs from "node:fs";
import { parse } from "@babel/parser";

const filePath = process.argv[2];
if (!filePath) {
  console.error("Usage: node scripts/compute_complexity.mjs <js_file>");
  process.exit(1);
}

const rawBuf = fs.readFileSync(filePath);
const code = rawBuf.toString("utf8");
const ast = parse(code, {
  sourceType: "unambiguous",
  errorRecovery: false,
});

const DECISION_TYPES = new Set([
  "IfStatement",
  "ConditionalExpression",
  "ForStatement",
  "ForInStatement",
  "ForOfStatement",
  "WhileStatement",
  "DoWhileStatement",
  "CatchClause",
]);

let decisions = 0;
const stack = [ast.program];

while (stack.length > 0) {
  const node = stack.pop();
  if (!node || typeof node !== "object") continue;

  if (DECISION_TYPES.has(node.type)) {
    decisions += 1;
  } else if (node.type === "SwitchCase" && node.test !== null) {
    decisions += 1;
  } else if (
    node.type === "LogicalExpression" &&
    (node.operator === "&&" || node.operator === "||" || node.operator === "??")
  ) {
    decisions += 1;
  }

  for (const key of Object.keys(node)) {
    if (key === "loc" || key === "comments" || key === "leadingComments" || key === "trailingComments") {
      continue;
    }
    const child = node[key];
    if (Array.isArray(child)) {
      for (let i = child.length - 1; i >= 0; i -= 1) {
        const item = child[i];
        if (item && typeof item.type === "string") {
          stack.push(item);
        }
      }
    } else if (child && typeof child.type === "string") {
      stack.push(child);
    }
  }
}

process.stdout.write(
  JSON.stringify({
    bytes: rawBuf.length,
    cyclomatic_complexity: 1 + decisions,
  }) + "\n"
);
