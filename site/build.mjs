// Turns site/content.md into https://www.shaheem.dev.
import { cpSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { marked } from "marked";

const template = readFileSync("site/page.html", "utf8");
const write = (file, content) => writeFileSync(`dist/${file}`, template.replace("{{content}}", () => content));

const content = readFileSync("site/content.md", "utf8").replace(/<!--.*?-->\s*/gs, "");

let row = 0;
const home = marked
  .parse(content)
  .replaceAll("<details>", () => `<details style="--row:${row++}">`);

rmSync("dist", { recursive: true, force: true });
cpSync("site/static", "dist", { recursive: true });
write("index.html", home);
write("404.html", `<p><em>hmm</em></p>\n<h1>This page got <em>crossed off.</em></h1>\n<p><a href="/">Back to the list</a></p>`);
