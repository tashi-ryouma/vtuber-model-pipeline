# VTuber Model Pipeline MVP（1体を最後まで作る版）

このリポジトリは **v001 など1体分を実際に最後まで出力すること** を最優先にしたMVPです。

## 正式に使うファイル（JSONに統一）

- `pipeline/config.json`
- `pipeline/variants.json`
- `assets/prompts/texture_prompts.json`
- `pipeline/scripts/check_env.py`
- `pipeline/scripts/01_generate_textures.py`
- `pipeline/scripts/02_apply_in_blender.py`
- `pipeline/scripts/03_export_vrm.py`
- `pipeline/scripts/mvp_build.py`

> 旧yamlファイルはMVP構成から削除済みです。

---

## 最初に準備するもの

1. **Blender**（PATHから `blender` 実行できること）
2. **Blender VRM Add-on**（VRM import/export のため必須）
3. **OpenAI APIキー**
4. VRoid Studioで作ったベースモデル
   - `assets/base/avatar_base.vrm` に配置
5. Blenderで一度だけ手動準備
   - `avatar_base.vrm` を読み込み
   - 必要ならマテリアル名を確認
   - `build/blend/base.blend` として保存

---

## 環境変数

```bash
export OPENAI_API_KEY="sk-..."
```

---

## v001 の意図（品質基準モデル）

- v001 は「可愛く印象に残る女性VTuber」を基準にした初期モデルです。
- 服はシンプルを維持しつつ、白・黒・ピンクに最小限アクセントを加える方針です。
- 最重要は顔と髪（目の印象、前髪シルエット、髪のツヤ・毛束感）で、配信画面でも強く認識できる見た目を優先しています。
- この v001 の仕上がりを、今後量産時の品質下限（商用品質の基準）として扱います。

---

## v001 サンプル

`pipeline/variants.json` には最初に試す `v001` が入っています。
- `palette/style/ornament` を使ってプロンプトを組み立て
- 出力テクスチャ名（`outfit_v001.png` など）を固定

---

## 実行前チェック（推奨）

```bash
python pipeline/scripts/check_env.py
```

チェック内容:
- `OPENAI_API_KEY` の有無
- 必須ファイル存在（config/variants/prompts/base vrm/base blend）
- Blender実行パス（`blender_executable`）
- 出力ディレクトリ作成可否

不足がある場合は `[NG]` で表示されます。

---

## dry-run の確認方法

```bash
python pipeline/scripts/mvp_build.py --variant v001 --dry-run
```

- 実コマンドだけ表示
- API呼び出し/Blender実行はしない
- パイプライン手順確認に使う

---

## actual-run の確認方法

```bash
python pipeline/scripts/mvp_build.py --variant v001
```

処理順:
1. `check_env.py`
2. `01_generate_textures.py`（OpenAI Images APIで outfit/hair/eyes 生成）
3. `02_apply_in_blender.py`（base.blendへ適用して `build/blend/v001.blend` 保存）
4. `03_export_vrm.py`（`build/vrm/v001.vrm` 出力）

失敗時は `=== STEP: ... ===` と `[FAILED]` で段階を特定できます。

---

## Blender/VRM Add-on 前提

- `02_apply_in_blender.py` は `config.json` の `material_map` 候補名から既存マテリアルを探索して適用します。
- ベースモデルのマテリアル名が一致しない場合、`pipeline/config.json` の `material_map` を更新してください。
- `03_export_vrm.py` は `bpy.ops.export_scene.vrm` を呼ぶため、VRM Add-on が有効化されている必要があります。

---

## 現時点で手動対応が必要な部分

- 初回の `base.blend` 作成（VRM import後の保存）
- 必要に応じた `material_map` 調整
- プロンプト/variant調整による見た目最適化

---

## 制約と未検証

- この環境では OpenAI API 実呼び出しと Blender + VRM Add-on 実行までは未検証です。
- `background=transparent` は生成結果により完全透過にならない場合があります。
- OpenAI Images API の仕様変更時は `01_generate_textures.py` のリクエスト項目更新が必要です。
