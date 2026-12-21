// Verifies a multiple-choice question bank: structural integrity and
// answer-length balance (the length of the correct option vs the other
// options, per question -- not an absolute word count, which means
// nothing on its own). Run after writing/rewriting any batch of questions.
//
// Usage:
//   node verify-quiz.mjs <path-to-questions.json> [expectedOptionCount]
//
// Expects a JSON file holding an array of questions shaped like:
//   { "id": "...", "question": "...", "options": ["...", ...], "correct": 0 }
import { readFileSync } from "node:fs";

const [, , questionsArg, expectedArg] = process.argv;
if (!questionsArg) {
  console.error("Usage: node verify-quiz.mjs <path-to-questions.json> [expectedOptionCount]");
  process.exit(1);
}

const expectedOptions = expectedArg ? Number(expectedArg) : 4;
const QUESTIONS = JSON.parse(readFileSync(questionsArg, "utf8"));

let errors = 0;
const ids = new Set();
const lengthRows = [];

for (const q of QUESTIONS) {
  if (ids.has(q.id)) { console.log("DUP ID:", q.id); errors++; }
  ids.add(q.id);

  if (!Array.isArray(q.options) || q.options.length !== expectedOptions) {
    console.log("BAD OPTIONS LENGTH:", q.id, q.options?.length); errors++;
  }
  if (q.correct != null && (q.correct < 0 || q.correct >= (q.options?.length ?? 0))) {
    console.log("BAD CORRECT INDEX:", q.id, q.correct); errors++;
  }

  if (Array.isArray(q.options) && q.correct != null) {
    const chars = q.options.map((o) => o.length);
    const otherChars = chars.filter((_, i) => i !== q.correct);
    const avgOther = otherChars.reduce((a, b) => a + b, 0) / otherChars.length;
    const ratio = chars[q.correct] / avgOther;
    const isExtreme = chars[q.correct] === Math.max(...chars) || chars[q.correct] === Math.min(...chars);
    lengthRows.push({ id: q.id, ratio, isExtreme, correctChars: chars[q.correct], avgOther: Math.round(avgOther * 10) / 10 });
  }
}

const flagged = lengthRows.filter((r) => r.isExtreme && (r.ratio >= 1.2 || r.ratio <= 1 / 1.2));
flagged.sort((a, b) => Math.max(b.ratio, 1 / b.ratio) - Math.max(a.ratio, 1 / a.ratio));

console.log(`\n--- SUMMARY (${QUESTIONS.length} questions) ---`);
console.log("structural errors:", errors);
if (lengthRows.length) {
  const mean = lengthRows.reduce((a, r) => a + r.ratio, 0) / lengthRows.length;
  console.log(`questions checked for length balance: ${lengthRows.length}, mean ratio: ${mean.toFixed(2)}`);
  console.log(`flagged (correct option is the extreme -- longest or shortest -- AND >=1.2x off the others' average): ${flagged.length}/${lengthRows.length}`);
  for (const r of flagged) console.log(`  ${r.id}: ratio ${r.ratio.toFixed(2)} (correct ${r.correctChars} chars vs avg ${r.avgOther})`);
}

process.exit(errors > 0 ? 1 : 0);
