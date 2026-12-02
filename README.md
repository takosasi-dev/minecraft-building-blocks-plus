# Minecraft 統合版(Building Blocks Plus)

![Building Blocks Plus。レンガの階段、石の縦ハーフ、木の 1/4 の板を 2 枚重ねた物、緑青の斜面、白い石のアーチと柱が並んでいる](docs/hero.png)

Minecraft 統合版(Bedrock Edition)のアドオン。バニラの建材(石材・レンガ・木材・原木・ガラスなど 211 種)と、
このアドオンで描いたオリジナル素材 260 種に、縦ハーフ・1/4 高さ・階段・斜面・柱・アーチなど 34 種類の形を付けた
ブロックを追加する。合計 **5,740 ブロック**(v1.5.0)。

バニラ素材の形は、元のブロックのテクスチャ・硬さ・音をそのまま使う。

> 非公式のアドオンです。Mojang Studios / Microsoft とは関係ありません。

- 名前空間 `hqblock:` / ビヘイビアパック `BuildingBlocksBP` / リソースパック `BuildingBlocksRP`
- **パックは `tools/generate.py` の出力**。直すのはスクリプト側(下の「作り直し方」)。パックの中のファイルを手で直しても、次の生成で消える
- ライセンスは [MIT](LICENSE)

---

## 主な機能

- **形 34 種**。素材の役割ごとに作る形を絞っている(全素材×全形にするとクリエイティブのインベントリを開くのが重くなるため)
  - 全素材: 縦ハーフ・1/4 高さ・ハーフ・階段・薄板・斜面の 6 形
  - 原木と構造材: さらに細柱・太柱・丸柱・梁・1/8 ブロック・薄床
  - 構造材(石材・レンガ・木材・石英と、オリジナルの瓦・石・大理石など)だけ: 角・アーチ・緩斜面・四角錐・手すり・柱頭・窓枠など
- **オリジナル素材 260 種**(和風 50 / 都市 67 / 装飾 60 / 中華 21 / 洋館 21 / SF・工場 20 / 自然・ファンタジー 21)。
  テクスチャは Python(Pillow)で描いたもの。バニラに無い正方形のフルブロックもある
- **開閉ブロック**: 扉向きの素材(板材・鉄・銅・ガラス、障子・襖・格子など)にトラップドアと引き戸
- **点灯/消灯**: オリジナルの照明・提灯などは右クリックで切り替え(消灯時は暗いテクスチャ)
- **水没**: フルブロック以外の形は水中に置ける(バニラのハーフと同じ)
- **向き変えレンチ**(`hqblock:wrench`、作業台で鉄インゴット 3＋棒 1): 右クリックで 90° 回す、スニーク＋右クリックで上付き⇔下付き。バニラの階段・ハーフ・原木の軸も回せる
- **形状チェンジャー**(`hqblock:shape_changer`、クリエイティブ専用): 置いたブロックを同じ素材の次の形へ変える
- **クリエイティブ**: 「建築」タブの中に素材の系統ごとのフォルダ 19 個
- **レシピ**: バニラ素材の形は石切台(元のブロック 1 個から)。オリジナル素材のフルブロックは作業台、その形は石切台

### 形の一覧

全素材:

| キー | 名前 | 石切台 1 個→ | 置き方 |
|---|---|---|---|
| vhalf | 縦ハーフ | 2 | 向いた方角の半分 |
| qlayer | 1/4 高さ | 4 | 同じ素材の上面に置くと 1→4 層に積み上がる。壊すと層数ぶん戻る |
| slab | ハーフ | 2 | クリック位置で上付き/下付き(バニラに無い素材用) |
| stairs | 階段 | 1 | 向き 4×上下。角の自動接続はしない |
| panel | 薄板 (2px) | 8 | 向いた方角の面に張り付く |
| slope | 斜面 | 2 | 向いた方角が高い(2px 8 段の階段状、屋根用) |

原木と構造材:

| キー | 名前 | 石切台 1 個→ | 置き方 |
|---|---|---|---|
| post | 細柱 (4×4) | 4 | 常に中央 |
| pillar | 太柱 (8×8) | 2 | 常に中央 |
| round | 丸柱 | 2 | 常に中央 |
| beam | 梁 (6×6) | 4 | 向いた方角に沿って水平に伸びる |
| eighth | 1/8 ブロック | 8 | 向き(隅)×上下 |
| plate | 薄床 (2px) | 8 | クリック位置で床/天井 |

構造材だけ:

| キー | 名前 | 石切台 1 個→ | 置き方 |
|---|---|---|---|
| qcorner | 1/4 コーナー | 4 | 北向き=北西、東向き=北東、南=南東、西=南西 |
| dcorner | 斜めコーナー | 4 | 隅の三角柱(2px 8 段の階段状) |
| slope_in / slope_out | 斜面の内角・外角 | 1 / 2 | 寄棟屋根の角 |
| stairs_in / stairs_out | 階段の内角・外角 | 1 | 向き 4×上下 |
| vhalf_l / panel_l | 縦ハーフの角・薄板の角 | 1 / 4 | L 字 |
| round_big | 大丸柱パーツ | 1 | 1/4 円。2×2 に 4 個置くと太い円柱 |
| arch | アーチ | 2 | 1/4 円。北向きと南向きを東西に並べると幅 2 の半円 |
| arch_big_low / _top_out / _top_in | 大アーチ(下・上外・上内) | 1 | 左右 2 組で幅 4 のアーチ |
| slope2_low / _high | 緩斜面(下・上) | 2 | 2 ブロックで 1 段上がる斜面 |
| pyramid | 四角錐 | 2 | 塔の屋根・尖塔の先に |
| rail | 手すり | 4 | 向いた方角の縁に付く |
| capital / column_base | 柱頭・柱礎 | 1 | 太柱の上下に |
| frame | 窓枠 | 2 | 縁だけの枠(中は空き) |

開閉ブロック(扉向きの素材だけ): `trapdoor`(トラップドア、右クリックで開閉)・`slidedoor`(引き戸、縦に積むと上下まとめて動く)。
開閉・点灯ブロックの隣に別のブロックを置くときはスニークしながら置く(バニラのドアと同じ)。

## 動作環境

- Minecraft 統合版 **1.26.20 以降**(`min_engine_version` とブロックの `format_version` が 1.26.20)
- Script API `@minecraft/server` **2.0.0**(レンチ・形状チェンジャー・積層・開閉・点灯に使う)
- ブロックの状態数が **23,804**。状態数はワールド全体で 65,536 が上限なので、状態数の多い他のアドオンとは同じワールドに入れられない。
  **Redstone Extensions(レッドストーン拡張アドオン)は単体で約 62,500 あるので、同じワールドには入れられない**
- 作り直す場合: Python 3(3.11 で確認)と Pillow。テストに Node.js

## 入れ方

このリポジトリには生成済みの `BuildingBlocksBP` / `BuildingBlocksRP` が入っているので、ビルドしなくても使える。

**.mcaddon にして入れる**

1. `BuildingBlocksBP` と `BuildingBlocksRP` の 2 フォルダを 1 つの zip にまとめ、拡張子を `.mcaddon` に変える
   (zip の中の一番上に 2 つのフォルダが並ぶ形)
2. その `.mcaddon` を開くと Minecraft に取り込まれる
3. ワールドの設定でビヘイビアパック「Building Blocks Plus」(日本語表示では「建材ブロック追加」)を有効にする(リソースパックは依存関係で一緒に入る)

Python があれば `python tools/build_mcaddon.py` で `dist/building_blocks_plus.mcaddon` を作れる(生成→検査→テストのあとに zip する)。
**このスクリプトは最後に、Windows 版(非 UWP 版)の `%APPDATA%\Minecraft Bedrock\Users\Shared\games\com.mojang` の
`behavior_packs` / `resource_packs` にも直接入れる**(manifest の UUID が同じフォルダを丸ごと置き換える。Minecraft の起動中は飛ばす)。
それが不要なら `generate.py`・`check.py` を個別に動かして、zip は自分で作る。

**フォルダのまま入れる(開発用)**

`com.mojang` の `development_behavior_packs` に `BuildingBlocksBP` を、`development_resource_packs` に `BuildingBlocksRP` を置く。

古い版で作ったワールドに、その後の版で無くなった形(v1.4.0・v1.5.0 で組み合わせを減らした)を置いていると、不明なブロックになる。

## 開発状況

v1.5.1(v1.5.0 の pack_icon を立体の絵に描き直した版。ブロックは v1.5.0 と同じ)。

- 実機では **v1.4.1 を読み込んで、コンテンツログにこのアドオンのエラー・警告が出ないこと**を確かめた
- **v1.5.0(作る形の組み合わせを 7,690 → 5,740 に減らした版)は、まだ実機で読み込んでいない**
- 各機能の動きも **実機では確認していない**。特に次の所:
  1. 左右が非対称な形(qcorner / dcorner / eighth / アーチ系 / round_big)の見た目と当たり判定が左右逆になっていないか。
     逆なら `tools/generate.py` の `GEO_FLIP_X = True` にして作り直す(ジオメトリの X 軸の向きが未確認のため用意したつまみ)
  2. 向き: 北を向いて置いた縦ハーフが北半分に、東を向いて置いたものが東半分に来るか。正面の絵がある素材(誘導灯など)の正面がプレイヤー側を向くか
  3. 1/4 高さの積層と、壊したときに戻る個数
  4. トラップドア・引き戸の開閉、発光ブロックの点灯/消灯、レンチ、形状チェンジャー(サバイバルでは断られるか)
  5. 水没(ハーフを水中に置く・バケツで水を入れる)
  6. 草ブロックの形の色(側面の縁だけ緑・上面がバイオームの色か)
- バニラや他のアドオンの作業台レシピとの衝突は `check.py` では見られない。コンテンツログの `has the same ingredients` で確かめる

## 作り直し方

```
python tools/generate.py        # materials.json × SHAPES と tex_*.py から BP/RP を作り直す
python tools/check.py           # 生成物の参照・状態数・レシピ衝突などを検査
node tools/test_rotate.mjs      # レンチの回し方のテスト
node tools/test_reshape.mjs     # 形状チェンジャーの名前の切り分けを全ブロックで検査
python tools/build_mcaddon.py   # 上の 4 つ → dist/building_blocks_plus.mcaddon → com.mojang へ導入
```

```
BuildingBlocksBP/        ビヘイビアパック(生成物)
  scripts/main.js        手書き: カスタムコンポーネント(レンチ・形状チェンジャー・積層・開閉・点灯)
  scripts/rotate.js      手書き: レンチの回し方
  scripts/reshape.js     手書き: 形状チェンジャーの形の切り替え
  scripts/shapes.js      生成物(generate.py の SHAPES の順)
  blocks/ recipes/ items/ item_catalog/ texts/ manifest.json   生成物
BuildingBlocksRP/        リソースパック(全部生成物)
tools/
  generate.py            生成の本体。形(SHAPES)・構造材(STRUCT_GROUPS / STRUCT_IDS / STRUCT_SKIP)・フォルダ(GROUPS)・VERSION
  materials.json         バニラ素材 211 種(テクスチャのパス・硬さ・音・名前)
  tex_common.py          オリジナル素材の描画で共通に使う道具と、tex_*.py の約束
  tex_wa.py ほか 7 本    オリジナル素材の系統ごとのテクスチャと素材定義(build(out_dir) を自動で拾う)
  check.py               生成物の検査
  vanilla_items.txt      バニラのアイテム ID 一覧(check.py がレシピの材料の実在を見る)
  test_rotate.mjs / test_reshape.mjs
  build_mcaddon.py       まとめて実行して .mcaddon を作る
```

- 手で書くのは `BuildingBlocksBP/scripts/` の main.js・rotate.js・reshape.js と `tools/` だけ。それ以外のパックの中身は毎回消して作り直す
- 素材を増やす: `tools/materials.json` に 1 行足す。オリジナル素材の系統を足すなら `tools/tex_<名前>.py` に `build(out_dir)` を書く
- 形を増やす: `generate.py` の `SHAPES` に 1 行(5 番目の要素で、全素材・原木と構造材・構造材だけ、のどれに作るかが決まる)。
  全素材に足すとブロック数と状態数が大きく増えるので、合う素材だけに付ける
- パックを更新したら `generate.py` の `VERSION` を上げる(上げないとワールドが古い版を掴んだまま)

### テクスチャについて

- **バニラ素材のテクスチャ画像は同梱していない**。`materials.json` には `textures/blocks/stone` のようなバニラのパスだけを書き、
  ゲーム本体のテクスチャがそのまま使われる
- `BuildingBlocksRP/textures/` にある画像(オリジナル素材とその消灯版、レンチ・形状チェンジャーのアイコン)は、
  すべて `tools/` のスクリプトが Pillow で描いたもの
- `materials.json` のテクスチャのパス・音・和名、`vanilla_items.txt` のアイテム ID は、Mojang の
  [bedrock-samples](https://github.com/Mojang/bedrock-samples) から機械的に拾った名前の一覧(画像そのものではない)。
  硬さは近い値を入れたもので、バニラと完全には一致しないことがある

## ライセンス

[MIT License](LICENSE)

Minecraft は Mojang Studios / Microsoft の商標です。このアドオンは非公式で、Mojang Studios / Microsoft とは関係ありません。
