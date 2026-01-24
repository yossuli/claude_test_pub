# Direct実行検証（キャッシュあり / direct_cached）

## 1. トークン集計サマリー

**コマンド**: `python3 count_tokens.py ~/.claude/projects/<project名> -c ./sessions_config.json -A direct_cached_type-to-interface,direct_cached_early-return,direct_cached_line-comment,direct_cached_arrow-function,direct_cached_template-literal,direct_cached_optional-chain,direct_cached_default-param,direct_cached_reduce-refactor,direct_cached_add-export`

```
GROUP / SESSION                              | TIME     | CALLS  | IN(New)   | CACHE      | OUT
direct_cached_type-to-interface              |    19.6s |   4    |     9,037 |    147,533 |      15
direct_cached_early-return                   |    22.6s |   4    |     4,984 |    139,675 |       6
direct_cached_line-comment                   |    16.9s |   4    |     3,855 |    125,327 |       8
direct_cached_arrow-function                 |    17.5s |   4    |     3,932 |    125,301 |       7
direct_cached_template-literal               |    19.6s |   4    |     5,259 |    158,106 |       9
direct_cached_optional-chain                 |    25.5s |   4    |     6,869 |    184,854 |      13
direct_cached_default-param                  |    17.9s |   4    |     4,386 |    138,594 |       8
direct_cached_reduce-refactor                |    19.0s |   4    |     4,291 |    131,552 |       8
direct_cached_add-export                     |    16.1s |   4    |     3,837 |    131,706 |      14
```

---

## 2. セッション詳細

**コマンド**: `python3 count_tokens.py ~/.claude/projects/<project名> -c ./sessions_config.json -A direct_cached_* -d 1`

### direct_cached_type-to-interface (4セッション)

| #   | Session UUID                         | TIME  | CALLS | IN(New)    | CACHE   | OUT |
| --- | ------------------------------------ | ----- | ----- | ---------- | ------- | --- |
| 1   | 7e0f75ee-b83f-4e4e-9983-65ea12e3c39d | 19.1s | 5     | **23,813** | 105,409 | 5   |
| 2   | 841b8d18-dd6b-410b-a40e-9984e802665a | 15.8s | 5     | 2,884      | 126,284 | 21  |
| 3   | cde49940-b08e-46a9-85cd-6e1160952949 | 21.6s | 7     | 4,756      | 179,238 | 17  |
| 4   | a73bb568-4705-4d80-93db-a2630be0c469 | 21.8s | 7     | 4,694      | 179,202 | 17  |

**外れ値**: #1（23,813）が他セッション（平均4,111）の5.8倍

### direct_cached_early-return (4セッション)

| #   | Session UUID                         | TIME  | CALLS | IN(New)    | CACHE   | OUT |
| --- | ------------------------------------ | ----- | ----- | ---------- | ------- | --- |
| 1   | 2fc0709d-4c95-4aa5-8195-db5e46e764af | 37.0s | 9     | **11,276** | 231,025 | 9   |
| 2   | 98c790fa-3b8e-429f-88b8-fe74cddfba6f | 13.1s | 3     | 1,233      | 75,060  | 3   |
| 3   | 08591c09-6796-4334-aecf-1e5d82f900cc | 20.5s | 5     | 3,819      | 126,334 | 5   |
| 4   | 240ac6d0-aa7c-488f-a13b-c1c1bb4dd463 | 19.9s | 5     | 3,606      | 126,280 | 5   |

**外れ値**: #1（11,276）が他セッション（平均2,886）の3.9倍、CALLS=9も異常

### direct_cached_line-comment (4セッション)

| #   | Session UUID                         | TIME  | CALLS | IN(New) | CACHE   | OUT |
| --- | ------------------------------------ | ----- | ----- | ------- | ------- | --- |
| 1   | f64d40c9-f4c1-4c7b-b86b-16921382287e | 18.6s | 5     | 6,947   | 122,306 | 5   |
| 2   | 12f4195e-3017-4346-b8b5-b9908774f66e | 15.1s | 5     | 2,919   | 126,340 | 15  |
| 3   | f9a48b09-5a63-40c8-a9dc-8d21f938cea6 | 16.0s | 5     | 2,786   | 126,336 | 5   |
| 4   | 129e339a-5b78-4418-8aa0-ad92ab6b5c55 | 17.9s | 5     | 2,768   | 126,325 | 5   |

**備考**: 比較的安定（初回がやや高い程度）

### direct_cached_arrow-function (4セッション)

| #   | Session UUID                         | TIME  | CALLS | IN(New) | CACHE   | OUT |
| --- | ------------------------------------ | ----- | ----- | ------- | ------- | --- |
| 1   | 024bd603-6583-4c53-b97c-d9357c340221 | 18.2s | 5     | 6,920   | 122,297 | 12  |
| 2   | 59f440c4-9d6a-48db-8c76-c50620b8ca9a | 16.6s | 5     | 2,896   | 126,299 | 5   |
| 3   | 0c013698-77c4-44fd-8942-7bdd0c8bb22c | 17.8s | 5     | 2,978   | 126,301 | 5   |
| 4   | 40549f6a-f0b2-4bbf-a45b-78bf9a699f16 | 17.3s | 5     | 2,933   | 126,307 | 5   |

**備考**: 初回がやや高い以外は安定

### direct_cached_template-literal (4セッション)

| #   | Session UUID                         | TIME  | CALLS | IN(New) | CACHE   | OUT |
| --- | ------------------------------------ | ----- | ----- | ------- | ------- | --- |
| 1   | 475cffb9-241f-4959-9270-dac6f3ecc932 | 23.3s | 7     | 9,044   | 175,497 | 7   |
| 2   | a6f9c42a-ecc8-44fd-811c-c0fdd2244127 | 20.2s | 7     | 4,649   | 179,175 | 7   |
| 3   | 3dcfea81-9fa4-4859-8081-3b76b74804bb | 18.5s | 6     | 4,407   | 151,393 | 6   |
| 4   | d02acc3c-dabf-4e93-886f-8c3f85f39519 | 16.3s | 5     | 2,937   | 126,357 | 15  |

**備考**: 初回が高く、徐々に安定

### direct_cached_optional-chain (4セッション)

| #   | Session UUID                         | TIME  | CALLS | IN(New) | CACHE   | OUT |
| --- | ------------------------------------ | ----- | ----- | ------- | ------- | --- |
| 1   | d3dbd133-6812-4518-b0b9-a54cd187e3d0 | 30.2s | 8     | 10,933  | 201,816 | 12  |
| 2   | e1aaf07e-333c-45dd-856a-86ead191ad6e | 27.4s | 8     | 6,756   | 205,579 | 20  |
| 3   | 3b053adc-5c88-40cb-ba8f-479b0f37b695 | 25.8s | 8     | 6,769   | 205,671 | 14  |
| 4   | 3a27c944-6d55-47ac-9f3d-7cbdf5a3c868 | 18.8s | 5     | 3,018   | 126,350 | 5   |

**備考**: CALLS=8が多く、#4のみ安定（CALLS=5）

### direct_cached_default-param (4セッション)

| #   | Session UUID                         | TIME  | CALLS | IN(New) | CACHE   | OUT |
| --- | ------------------------------------ | ----- | ----- | ------- | ------- | --- |
| 1   | e8c44b11-f3e3-4aed-b96e-7ffe57fbf38e | 18.5s | 5     | 6,992   | 122,333 | 5   |
| 2   | cf797a17-30d1-491f-a8c7-5cb6c62edf57 | 20.9s | 7     | 4,785   | 179,274 | 17  |
| 3   | ce3fdd10-ef18-4fb3-ba68-6d02c1e97dc5 | 16.0s | 5     | 2,991   | 126,440 | 5   |
| 4   | 939ca8c6-d57f-4763-b9d6-af83a99e4cd3 | 16.0s | 5     | 2,775   | 126,330 | 5   |

**備考**: 初回がやや高い以外は安定

### direct_cached_reduce-refactor (4セッション)

| #   | Session UUID                         | TIME  | CALLS | IN(New) | CACHE   | OUT |
| --- | ------------------------------------ | ----- | ----- | ------- | ------- | --- |
| 1   | 28869ffb-2b91-4ca6-a5d3-fe5f2a7ba936 | 19.8s | 6     | 8,429   | 147,307 | 6   |
| 2   | b4bd49ed-b2de-4cb5-b4ca-9a60cd4fd6bc | 19.2s | 5     | 2,896   | 126,298 | 5   |
| 3   | 88bb7033-899c-4951-87c5-c0f834ccf8ee | 18.7s | 5     | 2,898   | 126,300 | 5   |
| 4   | 60f1a7fe-7a6c-4ac1-aaa8-c8bba8667709 | 18.3s | 5     | 2,941   | 126,303 | 15  |

**備考**: 初回がやや高い以外は安定

### direct_cached_add-export (4セッション)

| #   | Session UUID                         | TIME  | CALLS | IN(New) | CACHE   | OUT |
| --- | ------------------------------------ | ----- | ----- | ------- | ------- | --- |
| 1   | 61912e6c-4bae-4433-b92f-7e5919ae5a90 | 18.1s | 6     | 6,937   | 147,981 | 32  |
| 2   | c905b92f-ed2b-4e68-9c94-60d8b3d28e3e | 17.9s | 5     | 2,910   | 126,280 | 5   |
| 3   | f21bf1cb-9bda-4d61-92d3-95ba6123900c | 13.5s | 5     | 2,730   | 126,274 | 5   |
| 4   | 81d1a837-2add-4ec5-b9d5-43d281424dee | 14.9s | 5     | 2,772   | 126,289 | 15  |

**備考**: 初回がやや高い以外は安定

---

## 3. キャッシュ効果の分析

### first vs cached 比較

| タスク            | first IN(New) | cached 平均IN(New) | 削減率    |
| ----------------- | ------------- | ------------------ | --------- |
| type-to-interface | 85,487        | 9,037              | **9.5x**  |
| early-return      | 56,922        | 4,984              | **11.4x** |
| line-comment      | 81,787        | 3,855              | **21.2x** |
| arrow-function    | 56,333        | 3,932              | **14.3x** |
| template-literal  | 68,369        | 5,259              | **13.0x** |
| optional-chain    | 56,536        | 6,869              | **8.2x**  |
| default-param     | 83,275        | 4,386              | **19.0x** |
| reduce-refactor   | 56,358        | 4,291              | **13.1x** |
| add-export        | 56,199        | 3,837              | **14.6x** |
| **合計**          | **66,807**    | **5,161**          | **12.9x** |

---

## 4. 外れ値の分析

### 特定した外れ値

| タスク            | セッション | IN(New) | 他平均 | 倍率 | 原因推測                 |
| ----------------- | ---------- | ------- | ------ | ---- | ------------------------ |
| type-to-interface | #1         | 23,813  | 4,111  | 5.8x | キャッシュウォームアップ |
| early-return      | #1         | 11,276  | 2,886  | 3.9x | CALLS=9（リトライ発生）  |

### 除外判断

これらの外れ値はキャッシュの構造に起因するものであり、**除外せずに分析に含める**。
実運用での期待値をより正確に反映するため。

---

## 5. タスク定義

`direct_first.md` と同一のタスク定義を使用。

---

## 6. 備考

- 各タスクはキャッシュ有効状態で実行（`DISABLE_PROMPT_CACHING` なし）
- 成功率: 36/36 (100%)
- `direct_first` との比較で平均13倍のトークン削減を確認
