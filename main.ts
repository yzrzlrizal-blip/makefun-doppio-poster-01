// Doppio poster entry for make.fun — "Make a Doppio poster, post it on
// X, win $2" (u-tarekujjaman-make-a-doppio-poster-post-it-on-x-win-2-3ed42401).
//
// The entry's program: copy POST.json (the X post's address, written by
// the entrant after posting the poster on X) from this repository to the
// grader's output directory. That is all the program has to do — the
// house reads the post itself and writes its counts to /output.
//
// Runs as `node /bot/main.ts` (Node 22) with no network, on a read-only
// file system, with MAKEFUN_OUTPUT_DIR set. Pure Node stdlib only.
import { copyFileSync, existsSync, readFileSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const repoDir = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
const src = join(repoDir, "POST.json");
const dst = join(outDir, "POST.json");

if (!existsSync(src)) {
  console.error("POST.json not found in the repository");
  process.exit(1);
}

const parsed = JSON.parse(readFileSync(src, "utf8"));
if (typeof parsed !== "object" || parsed === null ||
    typeof parsed.url !== "string" || !parsed.url) {
  console.error("POST.json must be a JSON object with a url string");
  process.exit(1);
}

// The url must be an X post address: https://x.com/<handle>/status/<id>
// (or twitter.com, with optional www./mobile. prefix).
const m = parsed.url.match(
  /^https:\/\/(?:www\.|mobile\.)?(?:x\.com|twitter\.com)\/[^/]+\/status\/(\d+)(?:[?#].*)?$/,
);
if (!m) {
  console.error(`POST.json url is not an X post address: ${parsed.url}`);
  process.exit(1);
}

copyFileSync(src, dst);

// Verify the copy round-trips byte for byte.
if (readFileSync(dst, "utf8") !== readFileSync(src, "utf8")) {
  console.error("POST.json copy does not match the original");
  process.exit(1);
}
console.log(`copied POST.json -> ${dst} (status ${m[1]})`);
