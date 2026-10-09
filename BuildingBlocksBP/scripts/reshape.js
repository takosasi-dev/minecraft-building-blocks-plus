// 形状チェンジャーの判定（@minecraft/server に依存しない純粋関数。tools/test_reshape.mjs でテスト）
import { SHAPES } from "./shapes.js";

const NS = "hqblock:";

/** "hqblock:<素材>_<形>" を素材と形に分ける。素材にも形にも _ が入るので、末尾に一致する最長の形を採る */
export function splitShape(typeId) {
  if (!typeId.startsWith(NS)) return undefined;
  let shape;
  for (const s of SHAPES) if (typeId.endsWith("_" + s) && s.length > (shape?.length ?? 0)) shape = s;
  return shape && { mat: typeId.slice(NS.length, -shape.length - 1), shape };
}

/** 同じ素材で step 方向（1=次, -1=前）にある形の typeId。素材ごとに持つ形が違うので exists(id) で実在を確かめる */
export function nextShape(typeId, step, exists) {
  const p = splitShape(typeId);
  if (!p) return undefined;
  const n = SHAPES.length;
  const i = SHAPES.indexOf(p.shape);
  for (let k = 1; k < n; k++) {
    const id = `${NS}${p.mat}_${SHAPES[(((i + step * k) % n) + n) % n]}`;
    if (exists(id)) return id;
  }
  return undefined;
}

/**
 * 変えた先のステート。向き・上下・点灯・開閉など両方にあるものは引き継ぎ、無いものは既定値
 * @returns {Record<string, string | number | boolean>}
 */
export function carryStates(from, toDefaults) {
  /** @type {Record<string, string | number | boolean>} */
  const out = {};
  for (const k in toDefaults) out[k] = k in from ? from[k] : toDefaults[k];
  return out;
}
