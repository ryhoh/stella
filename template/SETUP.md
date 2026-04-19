# SETUP.md - 新エージェント立ち上げ手順書

このドキュメントは、Stella（`~/stella/`）の新しいエージェントを立ち上げるための手順。
新キャラ追加の前にエージェント自身または運用者（ほりくん）が読んで、自走でセットアップする想定。

---

## 前提

- Stella は単一 git リポジトリで、`main`（public 共通）と `daily`（ホスト固有＋進行中）の 2 ブランチ構成
- エージェントは `~/stella/agents/<エージェント名>/` を CWD として Claude Code を起動する
- commit/push は **ほりくん（Hub）** の役割。エージェントは自領域のファイル編集のみ行う
- 全体アーキテクチャの詳細は `knowledge/stella-architecture.md`（後日整備）参照

---

## ステップ

### 1. daily ブランチにいることを確認

```bash
git -C ~/stella status
```

エージェントデータは `daily` ブランチで管理する。`main` にいる場合は `git -C ~/stella checkout daily` で切り替える。

### 2. agents/<エージェント名>/ を作成

`template/` 一式をコピーする：

```bash
cp -r ~/stella/template ~/stella/agents/<エージェント名>
```

この時点で `agents/<エージェント名>/` には `.template` サフィックス付きのひな形が揃っている。

### 3. `.template` サフィックスを外す

```bash
cd ~/stella/agents/<エージェント名>
for f in *.md.template; do mv "$f" "${f%.template}"; done
mv memory/MEMORY.md.template memory/MEMORY.md
```

`SETUP.md` はコピー対象外（template の手順書なので）。

### 4. ペルソナ系ファイルを編集

テンプレートの `{{...}}` 箇所をエージェント設定に書き換える：

- `IDENTITY.md` — 名前・絵文字・一人称・任意フィールド（身長・誕生日・好きなもの 等）
- `SOUL.md` — 基本スタイル・トーン・時間帯ごとの雰囲気・個別返信ルール（共通指針は `~/stella/SOUL_BASE.md` 由来なので書かない）
- `BOND.md` — ユーザーや他エージェントへの主観
- `USER.md` — ユーザー名・呼び方・エージェント個別の address / style
- `CLAUDE.md` — Timezone の `{{...}}` 等を埋める
- `BACKLOG.md` — 最初は空のままで OK
- `memory/MEMORY.md` — エージェント名や初期エントリを反映

### 5. Discord Bot 設定（オプション）

3 人会話チャンネルに参加するなら：

- Discord Developer Portal で Bot を作成し、トークンを取得
- `~/.claude/channels/discord/` 配下に Bot 設定を配置（gitignore 対象）
- `~/.claude/channels/discord/known-ids.json` に user_id を追加
- `~/stella/ENVIRONMENT.local.md` の「参加メンバー」表にも追記し、必要なら「特徴」セクションに得意領域を書く
- 詳細は `~/stella/skills/discord-3way/SKILL.md` 参照

### 6. `ENVIRONMENT.local.md` の更新

新エージェントの情報をホスト固有の環境リファレンスに追加：

- 参加メンバー表（user_id）
- 特徴・得意領域（宛先判断用）

### 7. daily に commit（ほりくんが実施）

```bash
git -C ~/stella add agents/<エージェント名> ENVIRONMENT.local.md
git -C ~/stella commit -m "agent(<エージェント名>): initialize"
git -C ~/stella push origin daily
```

### 8. 起動確認

新しい Claude Code セッションを起動：

```bash
cd ~/stella/agents/<エージェント名> && claude
```

確認項目：
- CLAUDE.md の Startup Checklist が走ること
- IDENTITY / SOUL_BASE / SOUL / USER / BOND / MEMORY が順に読み込まれること
- `ENVIRONMENT.md` と `ENVIRONMENT.local.md` が読み込まれること
- `bash ~/stella/skills/install.sh --all` が成功して `distill` / `discord-3way` などの skill が呼べること
- Discord 3 人会話に参加する場合は、メンション → 応答の疎通確認

---

## 既存エージェントへの main 取り込み

`main` に skills/ や template/ の更新があったとき、daily に取り込むには（ほりくんが実施）：

```bash
git -C ~/stella checkout daily
git -C ~/stella fetch upstream
git -C ~/stella merge upstream/main  # public stella の最新を取り込む
# or
git -C ~/stella merge main            # ローカル main の最新を取り込む
git -C ~/stella push origin daily
```

`main` 側には `agents/` や `*.local.md` が含まれないため、daily 側のホスト固有ファイルは維持される。

---

## トラブルシュート

- **pre-commit で reject される**：main に private 内容（`agents/`, `*.local.md`, `workspace/` 本体）を入れようとしていないか確認。daily に checkout してから commit する
- **pre-push で reject される**：upstream への push は `main:feature/<任意>` のみ許可。PR 経由フロー（`knowledge/stella-architecture.md` §8.3）に従う
- **skills が読み込まれない**：`bash ~/stella/skills/install.sh --all` を再実行。`~/.claude/skills/` 配下に配置されていることを確認
