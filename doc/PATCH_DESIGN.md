# 补丁设计

> 记录尚未定型的改动：问题、原因假设与候选落点，取值以 `patch_lib/tuning.py` 为准。结论并入 [DESIGN.md](DESIGN.md) 与 [IMPLEMENTATION.md](IMPLEMENTATION.md) 后，从本文件删除对应条目。

## 地下与下界

对局反馈集中在两处：下界进度慢，挖矿耗时长。两者都指向地下可探索空间不足，而不是战斗或生存压力过高。

### 观察

- 岩浆湖密度低：主世界的 `lake_lava_surface` 与 `lake_lava_underground` 每区块生成概率原版分别为 `1/200` 与 `1/9`。
- 矿洞开口少：地表可进入的洞穴与峡谷开口，不足以支撑沿洞穴快速下潜的路线。
- 含水层阻隔：被水填充的洞穴段增加挖掘、排水与照明成本，使部分洞穴无法通行。
- 下界岩浆来源不同：下界群系引用 `minecraft:spring_lava`（玄武岩三角洲除外），没有 `lake_lava_*`；岩浆海由 `noise_settings/nether.json` 的 `default_fluid`（`minecraft:lava`）与地形给出。

### 原因假设

- 岩浆湖少使熔岩桶、黑曜石与岩浆照明这些低成本路线变慢，玩家转向长时间挖掘。
- 洞穴入口少使「找到入口并沿洞穴下潜」的物流路线失效，挖矿退化为垂直矿井。
- 含水层把可通行洞穴切成交替的含水段，进一步减少实际可用的洞穴长度。

### 候选落点

| 问题 | 原版 | 旋钮 | 状态 |
| --- | --- | --- | --- |
| 地表岩浆湖密度 | `rarity_filter.chance` `200` | `LAKE_LAVA_SURFACE_CHANCE` | 1.18.2 起 |
| 地下岩浆湖密度 | `rarity_filter.chance` `9` | `LAKE_LAVA_UNDERGROUND_CHANCE` | 1.18.2 起 |
| 洞穴与峡谷入口 | `cave` 的 `probability` `0.15`、`canyon` 的 `probability` `0.01` | `CARVER_PROBABILITY` | 接口已留，取原版 |
| 含水层 | `aquifers_enabled` `true`（26.1 与 26.2）；26.3 起为 `aquifers` 配置对象 | 无 | 待评估 |
| 下界岩浆暴露 | `spring_lava` 的 `count` `20` | 无 | 待评估 |

洞穴入口与含水层都落在 [DESIGN.md](DESIGN.md) 的「不改项」内：前者属于洞穴生成，后者属于地下危险。采纳任一候选落点前，先修订该节的职责边界，再进入实施。

### 岩浆湖

- 落点：`data/minecraft/worldgen/placed_feature/lake_lava_surface.json` 与 `lake_lava_underground.json`。
- 基线：`common/vanilla/1_18_2/` 覆盖 1.18.2 至 1.21.11，地表岩浆湖到 26.3 仍是同一份，解析后与 1.18.2 相同；`lake_lava_underground` 从 26.1 起改用 `common/vanilla/26_1/`，因为 26.1 把空气判定写成 `matching_block_tag`，placement 形态与之前的 `matching_blocks` 不同。
- 覆盖范围：1.18.2 至 1.21.11 与 26.1 至 26.3。26.x 中两个文件在 26.1 至 26.3 内容相同，主包即可覆盖全部 26.x，不需要 overlay。
- 1.16.5 与 1.17.1 不适用：没有 `placed_feature` 目录，`configured_feature/lake_lava.json` 是单个 decorated 特征，地表与地下共用一份放置，无法分开调整。
- 只改 `rarity_filter.chance`，其余 placement 条目保持原版。
- `lake_lava_underground` 的 `surface_relative_threshold_filter` 仍把候选位置限制在地表以下 5 格以外，试点不放开这个下界。
- 两个文件只作用于主世界群系，下界不受影响。

`chance` 是每 `chance` 个区块尝试一次，密度与 `chance` 成反比。

### 验收

- 每个版本的产物中两个文件相对该版本基线只有 `rarity_filter.chance` 一个字段不同。
- 1.18.2 至 1.21.11 与 26.1 至 26.3 的产物都包含这两个文件。
- 主包产物对 26.1 至 26.3 均生效；26.2 与 26.3 的 overlay 不含这两个文件。
- 除既有的怪物房两个文件外，产物不包含其他 `placed_feature` 文件。
- 未登记的规则键在构建时报错，不静默忽略。

### 待验证

- 试点密度下，地下岩浆湖的实际出现频率与深度分布是否足以支撑熔岩桶与黑曜石路线。
- 地表岩浆湖增加带来的坠落与岩浆伤害，是否抵消物流收益。[DESIGN.md](DESIGN.md) 的「只改物流，不改危险」把岩浆列为危险，这项试点因此需要在实测中同时记录收益与死亡。
- 洞穴入口与含水层是否真的构成瓶颈，还是岩浆湖密度足以覆盖这两项。
- 下界岩浆暴露应改 `spring_lava` 的 `count`，还是调整 `noise_settings/nether.json` 的地形与流体：前者只增加岩浆泉，后者改变岩浆海范围。

### 矿洞接口

改矿洞开口的通道已建好，取值仍是原版，因此产物不变。

- 工厂：`patch_lib.worldgen.carver`，只改 `probability`，其余字段原样保留。
- 旋钮：`tuning.CARVER_PROBABILITY`，键为 `cave` 与 `canyon`；`None` 表示取原版，此时目标从表里除去，补丁不产出任何文件。
- 字段层级：26.1 至 26.3-snapshot-1 把值放在 `config.probability`，26.3-snapshot-2 起放在顶层 `probability`。工厂按文件是否含 `config` 判定，不按版本号分支。
- 目录名：26.1 至 26.3-snapshot-1 用 `worldgen/configured_carver/`，26.3-snapshot-2 起用 `worldgen/carver/`。

主包区间跨越这次改名，登记在主包会让 26.3 收到一份指向旧目录的文件，因此 carver 全部走 overlay：

| overlay | 数据格式 | 目录 | 基线 |
| --- | --- | --- | --- |
| `26_1_carver` | `100.0` ~ `108.0` | `configured_carver/` | `common/vanilla/26_1/configured_carver__cave.json`、`configured_carver__canyon.json` |
| `26_3_carver` | `109.0` ~ `121.0` | `carver/` | `common/vanilla/26_3/carver__cave.json`、`carver__canyon.json` |

启用步骤：把 `CARVER_PROBABILITY` 的 `None` 改成目标值，按上表在两个 overlay 下各建一个 `carver__multi.py` 并补基线，再把两个 overlay 登记进 `26_1/pack___mcmeta.py` 的 `overlays.entries`。

只改开口概率。26.3 起 `cave` 另有 `count`（原版 `very_biased_to_bottom`，`0` ~ `14`）与 `thickness`，地表的洞口分布还受 `placed_feature` 与含水层影响，需要时再逐个接入工厂。

验收：产物中不出现任何 carver 文件；启用后每个 overlay 相对基线只有 `probability` 一处差异。
