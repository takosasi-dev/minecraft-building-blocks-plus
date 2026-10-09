// 形状チェンジャーの判定テスト。  node tools/test_reshape.mjs（generate.py の後に実行）
import assert from "node:assert/strict";
import { readdirSync } from "node:fs";
import { SHAPES } from "../BuildingBlocksBP/scripts/shapes.js";
import { carryStates, nextShape, splitShape } from "../BuildingBlocksBP/scripts/reshape.js";

// 生成した全ブロックで、名前から形を正しく切り出せる（blocks/<形>/<素材>_<形>.json）
const dir = new URL("../BuildingBlocksBP/blocks/", import.meta.url);
const ids = new Set();
for (const shape of readdirSync(dir)) {
  for (const f of readdirSync(new URL(shape + "/", dir))) {
    const id = "hqblock:" + f.replace(/\.json$/, "");
    assert.equal(splitShape(id)?.shape, shape, id);
    ids.add(id);
  }
}
const exists = (id) => ids.has(id);

// 次の形を巡って一周で戻る。石はオリジナル素材専用の full や扉を持たないので、それを飛ばす
const stone = SHAPES.filter((s) => exists(`hqblock:stone_${s}`));
assert.ok(stone.length < SHAPES.length);
let id = `hqblock:stone_${stone[0]}`;
for (let i = 1; i <= stone.length; i++) {
  id = nextShape(id, 1, exists);
  assert.equal(id, `hqblock:stone_${stone[i % stone.length]}`);
}
assert.equal(nextShape(`hqblock:stone_${stone[0]}`, -1, exists), `hqblock:stone_${stone.at(-1)}`);
assert.equal(nextShape("minecraft:stone", 1, exists), undefined);

// ステートは共通のものだけ引き継ぎ、先に無いもの（層数）は捨て、足りないものは既定値
assert.deepEqual(
  carryStates({ "minecraft:cardinal_direction": "east", "hqblock:layer": 3 },
    { "minecraft:cardinal_direction": "north", "minecraft:vertical_half": "bottom" }),
  { "minecraft:cardinal_direction": "east", "minecraft:vertical_half": "bottom" });

console.log(`test_reshape: ok (${ids.size} blocks)`);
