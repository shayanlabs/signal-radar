// Copies the pipeline's JSON (../data) into web/data before every build.
// If ../data is not reachable (for example a deploy that only uploads web/),
// the committed copy in web/data is used as is.
import { cpSync, existsSync, mkdirSync, readdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, "..", "..", "data");
const target = join(here, "..", "data");

if (!existsSync(source)) {
  console.log("sync-data: ../data not found, using web/data as it is");
  process.exit(0);
}
mkdirSync(target, { recursive: true });
let copied = 0;
for (const name of readdirSync(source)) {
  if (name.endsWith(".json")) {
    cpSync(join(source, name), join(target, name));
    copied += 1;
  }
}
console.log(`sync-data: copied ${copied} file(s) from ../data`);
