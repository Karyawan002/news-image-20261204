// News-image entry for make.fun bounty news-image-20261204 (Node 22, stdlib only).
//
// The entry image lives beside this file as entry.png: a 1024x1024 newspaper
// front page drawn by draw_image.py, summing up Friday 4 December 2026.
// This program copies it to the grader's output directory and reports, on
// stderr, any gate limit the picture is past (1 MiB, 1024x1024, PNG or JPEG),
// so a local run shows a problem before submitting.
//
// Local run:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync, readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';

const OUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const SRC = new URL('./entry.png', import.meta.url);
const DEST = join(OUT_DIR, 'entry.png');

mkdirSync(OUT_DIR, { recursive: true });
copyFileSync(SRC, DEST);

const problems = checkPicture(DEST);
for (const line of problems) console.error(line);

function checkPicture(path: string): string[] {
  const MAX_BYTES = 1048576;
  const MAX_SIDE = 1024;
  const buf = readFileSync(path);
  const size = statSync(path).size;
  const found: string[] = [];

  if (size > MAX_BYTES) {
    found.push(`picture cap: entry.png is ${size.toLocaleString('en-US')} bytes (max ${MAX_BYTES.toLocaleString('en-US')})`);
  }
  const dims = pngDimensions(buf);
  if (dims === null) {
    found.push('picture: entry.png is not a PNG whose size can be read from its IHDR');
  } else if (dims.width > MAX_SIDE || dims.height > MAX_SIDE) {
    found.push(`picture cap: entry.png is ${dims.width}x${dims.height} pixels (max ${MAX_SIDE}x${MAX_SIDE})`);
  }
  if (found.length > 0) {
    const facts = dims === null ? `${size} bytes` : `${size} bytes, ${dims.width}x${dims.height} pixels`;
    return [`main.ts: copied entry.png (${facts}), but the gate refuses it:`, ...found.map((l) => `  ${l}`)];
  }
  return [];
}

// Width and height from a PNG's IHDR chunk, or null when the bytes are not a PNG.
function pngDimensions(buf: Buffer): { width: number; height: number } | null {
  const SIG = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  if (buf.length < 24 || !SIG.every((v, i) => buf[i] === v)) return null;
  if (buf.toString('latin1', 12, 16) !== 'IHDR') return null;
  return { width: buf.readUInt32BE(16), height: buf.readUInt32BE(20) };
}
