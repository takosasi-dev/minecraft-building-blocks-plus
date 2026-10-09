// 向き変えレンチの判定テスト。  node tools/test_rotate.mjs
import assert from "node:assert/strict";
import { rotated } from "../BuildingBlocksBP/scripts/rotate.js";

const perm = (states) => ({
  getAllStates: () => ({ ...states }),
  withState: (k, v) => perm({ ...states, [k]: v }),
});
const turn = (states, id = "hqblock:stone_vhalf", sneak = false) => rotated(perm(states), id, sneak)?.getAllStates();

// 自作ブロック: 北→東→南→西→北
let s = { "minecraft:cardinal_direction": "north" };
const seen = [];
for (let i = 0; i < 4; i++) {
  s = turn(s);
  seen.push(s["minecraft:cardinal_direction"]);
}
assert.deepEqual(seen, ["east", "south", "west", "north"]);

// スニークで上下。向きは変えない
assert.deepEqual(turn({ "minecraft:cardinal_direction": "west", "minecraft:vertical_half": "bottom" }, undefined, true),
  { "minecraft:cardinal_direction": "west", "minecraft:vertical_half": "top" });
assert.equal(turn({ "minecraft:cardinal_direction": "west" }, undefined, true), undefined);

// バニラのドア等（cardinal_direction を持つ2ブロック組）は回さない
assert.equal(turn({ "minecraft:cardinal_direction": "north" }, "minecraft:oak_door"), undefined);

// バニラ階段: 4回で一周、全方向を通る
let w = { weirdo_direction: 0, upside_down_bit: false };
const dirs = new Set();
for (let i = 0; i < 4; i++) {
  w = turn(w, "minecraft:oak_stairs");
  dirs.add(w.weirdo_direction);
}
assert.equal(w.weirdo_direction, 0);
assert.equal(dirs.size, 4);
assert.equal(turn({ weirdo_direction: 1, upside_down_bit: false }, "minecraft:oak_stairs", true).upside_down_bit, true);

// 原木の軸、向きの無いブロック
assert.equal(turn({ pillar_axis: "y" }, "minecraft:oak_log").pillar_axis, "x");
assert.equal(turn({}, "hqblock:stone_post"), undefined);

console.log("test_rotate: ok");
