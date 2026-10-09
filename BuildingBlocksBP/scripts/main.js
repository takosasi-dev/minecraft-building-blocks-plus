import { system, BlockPermutation, BlockTypes, EquipmentSlot, GameMode, ItemStack } from "@minecraft/server";
import { rotated } from "./rotate.js";
import { carryStates, nextShape } from "./reshape.js";

// カスタムコンポーネントのハンドラの中は読み取り専用で setPermutation が例外になる（他アドオンの実機で確認済み）。
// 書き換えは system.run で次の tick に回し、その間に壊されていないか typeId で確かめてから行う。
function later(block, fn) {
  const { dimension, location, typeId } = block;
  system.run(() => {
    const b = dimension.getBlock(location);
    if (b?.typeId === typeId) fn(b);
  });
}

const LAYER = "hqblock:layer";

// 仕様は world.beforeEvents.playerPlaceBlock だが @minecraft/server 2.0.0 stable には無いので、
// 同じ情報が取れるブロックのカスタムコンポーネント（beforeOnPlayerPlace）で積層する。
const qlayer = {
  beforeOnPlayerPlace(ev) {
    // 積めるのは同じマテリアルの qlayer の「上面」をクリックしたときだけ。
    // 側面クリック・layer=4・別マテリアルは何もせず通常設置（仕様 11 章）。
    if (ev.face !== "Up" || !ev.player) return;
    const below = ev.block.below();
    if (!below || below.typeId !== ev.permutationToPlace.type.id) return;
    if (below.permutation.getState(LAYER) >= 4) return;

    // 先にキャンセル: 処理が途中で失敗してもアイテムは減らない
    ev.cancel = true;
    const player = ev.player;
    const loc = below.location;
    const dim = below.dimension;
    system.run(() => {
      const target = dim.getBlock(loc);
      if (!target || target.typeId !== ev.permutationToPlace.type.id) return;
      const n = target.permutation.getState(LAYER);
      if (n >= 4) return; // 同時操作で先に埋まった
      if (player.getGameMode() !== GameMode.Creative && !consumeOne(player, target.typeId)) return;
      target.setPermutation(target.permutation.withState(LAYER, n + 1));
    });
  },

  // 1個のブロックに n 層ぶん詰まっているので、壊したら n 個返す（既定ドロップ1個＋残り）
  onPlayerBreak(ev) {
    const n = ev.brokenBlockPermutation.getState(LAYER);
    if (!ev.player || ev.player.getGameMode() === GameMode.Creative || !(n > 1)) return;
    const c = ev.block.center();
    const { dimension } = ev;
    const id = ev.brokenBlockPermutation.type.id;
    system.run(() => dimension.spawnItem(new ItemStack(id, n - 1), c)); // ハンドラ内は書き込み不可なので次の tick に
  },
};

function consumeOne(player, typeId) {
  const eq = player.getComponent("minecraft:equippable");
  const item = eq?.getEquipment(EquipmentSlot.Mainhand);
  if (!item || item.typeId !== typeId) return false;
  if (item.amount > 1) {
    item.amount -= 1;
    eq.setEquipment(EquipmentSlot.Mainhand, item);
  } else {
    eq.setEquipment(EquipmentSlot.Mainhand, undefined);
  }
  return true;
}

// ---- 道具（レンチ・形状チェンジャー） --------------------------------------------
const TOOL_IDS = new Set(["hqblock:wrench", "hqblock:shape_changer"]);
const lastUse = new Map(); // 押しっぱなしで連続発火するのを間引く

function tooSoon(player) {
  const now = system.currentTick;
  if (now - (lastUse.get(player.id) ?? -99) < 6) return true;
  lastUse.set(player.id, now);
  return false;
}

// 向き変えレンチ（hqblock:wrench）
// 右クリック: 時計回りに向きを回す / スニーク+右クリック: 上付き⇔下付き
// バニラは1ブロックで完結するものだけ（階段・原木・ハーフ）。ドアやベッドは2ブロック組なので触らない
const wrench = {
  onUseOn(ev) {
    const player = ev.source;
    if (player.typeId !== "minecraft:player" || tooSoon(player)) return;
    const sneaking = player.isSneaking;
    later(ev.block, (block) => {
      const next = rotated(block.permutation, block.typeId, sneaking);
      if (next) block.setPermutation(next);
      else player.onScreenDisplay.setActionBar(sneaking ? "上下は切り替えられません" : "このブロックは回せません");
    });
  },
};

// 形状チェンジャー（hqblock:shape_changer）
// 右クリック: 同じ素材の次の形へ / スニーク+右クリック: 前の形へ。向き・上下・点灯などは引き継ぐ。
// サバイバルでは石切台の個数差（1/8ブロックは1個から8個、階段は1個）で増殖できてしまうのでクリエイティブ専用
const shapeChanger = {
  onUseOn(ev) {
    const player = ev.source;
    if (player.typeId !== "minecraft:player" || tooSoon(player)) return;
    const step = player.isSneaking ? -1 : 1;
    later(ev.block, (block) => {
      if (player.getGameMode() !== GameMode.Creative) {
        player.onScreenDisplay.setActionBar("形状チェンジャーはクリエイティブ専用です");
        return;
      }
      const id = nextShape(block.typeId, step, (t) => BlockTypes.get(t) !== undefined);
      if (!id) {
        player.onScreenDisplay.setActionBar("このブロックは形を変えられません");
        return;
      }
      const states = carryStates(block.permutation.getAllStates(), BlockPermutation.resolve(id).getAllStates());
      block.setPermutation(BlockPermutation.resolve(id, states));
      player.onScreenDisplay.setActionBar({ translate: `tile.${id}.name` });
    });
  },
};

// ---- 右クリックで開閉・点灯（hqblock:toggle） ----------------------------------
// トラップドア・引き戸は hqblock:open、発光素材は hqblock:lit を反転する。
// 引き戸は縦に並んだ同じ引き戸（上下2個まで）も一緒に動かす
const OPEN = "hqblock:open";
const LIT = "hqblock:lit";

const toggle = {
  onPlayerInteract(ev) {
    const { block, player } = ev;
    if (!player) return;
    const held = player.getComponent("minecraft:equippable")?.getEquipment(EquipmentSlot.Mainhand);
    if (TOOL_IDS.has(held?.typeId)) return; // 道具を持っているときは向き変え・形変えだけ
    later(block, (block) => {
      const s = block.permutation.getAllStates();
      const key = OPEN in s ? OPEN : LIT;
      const v = !s[key];
      block.setPermutation(block.permutation.withState(key, v));
      if (block.typeId.endsWith("_slidedoor")) {
        for (const step of [(b) => b.above(), (b) => b.below()]) {
          let b = step(block);
          for (let i = 0; i < 2 && b?.typeId === block.typeId; i++, b = step(b)) {
            b.setPermutation(b.permutation.withState(OPEN, v));
          }
        }
      }
      const sound = key === LIT ? "random.click" : v ? "random.door_open" : "random.door_close";
      block.dimension.playSound(sound, block.center());
    });
  },
};

system.beforeEvents.startup.subscribe((ev) => {
  ev.blockComponentRegistry.registerCustomComponent("hqblock:qlayer", qlayer);
  ev.blockComponentRegistry.registerCustomComponent("hqblock:toggle", toggle);
  ev.itemComponentRegistry.registerCustomComponent("hqblock:wrench", wrench);
  ev.itemComponentRegistry.registerCustomComponent("hqblock:shape_changer", shapeChanger);
});
