// 向き変えレンチの判定（@minecraft/server に依存しない純粋関数。tools/test_rotate.mjs でテスト）
const CW = { north: "east", east: "south", south: "west", west: "north" };
const WEIRDO_CW = { 0: 2, 2: 1, 1: 3, 3: 0 }; // 東→南→西→北（バニラ階段の weirdo_direction）
const AXIS_NEXT = { y: "x", x: "z", z: "y" };
/** 回した後のパーミュテーション。回せなければ undefined */
export function rotated(perm, typeId, sneaking) {
  const s = perm.getAllStates();
  const own = typeId.startsWith("hqblock:");
  if (sneaking) {
    if ("minecraft:vertical_half" in s)
      return perm.withState("minecraft:vertical_half", s["minecraft:vertical_half"] === "top" ? "bottom" : "top");
    if ("upside_down_bit" in s) return perm.withState("upside_down_bit", !s["upside_down_bit"]);
    return undefined;
  }
  if (own && "minecraft:cardinal_direction" in s)
    return perm.withState("minecraft:cardinal_direction", CW[s["minecraft:cardinal_direction"]]);
  if ("weirdo_direction" in s) return perm.withState("weirdo_direction", WEIRDO_CW[s["weirdo_direction"]]);
  if ("pillar_axis" in s) return perm.withState("pillar_axis", AXIS_NEXT[s["pillar_axis"]]);
  return undefined;
}

