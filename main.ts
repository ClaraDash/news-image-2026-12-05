// main.ts — entry program for news-image-20261205.
//
// The repository holds the finished front page as entry.png (1024x1024,
// under 1 MiB). This program does the one thing the competition needs:
// it copies that image, byte for byte, to $MAKEFUN_OUTPUT_DIR/entry.png
// and then proves the copy is a faithful, in-limits PNG before it exits.
// It uses only the Node standard library and never touches the network,
// so two runs in a row write identical bytes.

import { chmodSync, copyFileSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { createHash } from "node:crypto";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const MAX_BYTES = 1048576;
const MAX_SIDE = 1024;

const repoRoot = dirname(fileURLToPath(import.meta.url));
const source = join(repoRoot, "entry.png");

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "out";
const target = join(outDir, "entry.png");

function sha256(bytes: Buffer): string {
  return createHash("sha256").update(bytes).digest("hex");
}

function pngSize(bytes: Buffer): { width: number; height: number } {
  const magic = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  if (bytes.length < 24 || !magic.every((v, i) => bytes[i] === v)) {
    throw new Error("entry.png is not a PNG file");
  }
  if (bytes.toString("ascii", 12, 16) !== "IHDR") {
    throw new Error("entry.png has no IHDR chunk");
  }
  return { width: bytes.readUInt32BE(16), height: bytes.readUInt32BE(20) };
}

const original = readFileSync(source);
if (original.length > MAX_BYTES) {
  throw new Error(`entry.png is ${original.length} bytes, over the 1 MiB limit`);
}
const size = pngSize(original);
if (size.width > MAX_SIDE || size.height > MAX_SIDE) {
  throw new Error(`entry.png is ${size.width}x${size.height}, over the 1024x1024 limit`);
}

mkdirSync(outDir, { recursive: true });
copyFileSync(source, target);
chmodSync(target, 0o644);

const copied = readFileSync(target);
if (sha256(copied) !== sha256(original)) {
  throw new Error("copied entry.png does not match the repository image");
}
if (statSync(target).size !== original.length) {
  throw new Error("copied entry.png has a different size from the repository image");
}

console.log(
  `wrote ${target} (${size.width}x${size.height}, ${copied.length} bytes, sha256 ${sha256(copied)})`,
);
