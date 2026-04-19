# ENVIRONMENT.md - 環境リファレンス

新しく加わったエージェントが、現在の物理構成・Discord 構成・既存メンバーを素早く把握するための客観情報シート。

- 手順：`template/SETUP.md`
- 主観：各 env の `BOND.md`
- 時系列：各 env の `memory/`
- 全体アーキテクチャ：`knowledge/stella-architecture.md`（後日整備）
- **具体値（channel_id, user_id, メンバー特徴）**：`ENVIRONMENT.local.md`（private、各ホストで管理）

---

## 物理構成

### リポジトリ配置

- 単一 git リポジトリ：`~/stella/`
  - ローカル（作業場所）：clone の実体
  - remote `origin`：各ホストの private リポジトリ `stella_<ホスト名>`
  - remote `upstream`：public OSS リポジトリ `stella`
- ブランチ：
  - `main` — public `stella` と同期するクリーンな機能本体
  - `daily` — ホスト固有データ（`agents/`, `*.local.md`）＋進行中作業
- 運用の詳細は `knowledge/stella-architecture.md` 参照

### ディレクトリ構成

```
~/stella/
├── README.md / LICENSE / SOUL_BASE.md / ENVIRONMENT.md
├── ENVIRONMENT.local.md   # 具体値（private）
├── template/              # 新エージェント立ち上げ一式
├── skills/                # 共有スキルライブラリ
├── knowledge/             # 共有ナレッジ
├── workspace/             # エージェント間の一時共有（非追跡）
└── agents/<エージェント名>/
```

### skill の二重構造

- **ライブラリ本体**：`~/stella/skills/`（git 管理、全エージェント共通）
- **ランタイム配置**：`~/.claude/skills/`（`install.sh --all` でここへコピー）
- プロジェクト `.claude/` 配下には skill を置かない（gitignore で除外されるため）

---

## Discord 構成

### 3人会話チャンネル（構造）

- 運用プロトコル：`~/stella/skills/discord-3way/SKILL.md`
- 具体的な `chat_id` と参加メンバーの `user_id` は `ENVIRONMENT.local.md` に記載

### 参加メンバー（構造）

ホストごとに実在するメンバー構成は `ENVIRONMENT.local.md` を参照。本ファイルは構造のみ記述する。

- ユーザー 1 名（プロダクトオーナー／判断主）
- AI エージェント N 名（各々が独立した `agents/<名前>/` 領域を持つ）

> メンション表記は必ず `<@user_id>` 形式。名前だけ書いても通知は飛ばない。
> 一次情報は `~/.claude/channels/discord/known-ids.json`（gitignore、OS ユーザー共通）。

### アクセス管理

- `~/.claude/channels/discord/access.json`（gitignore）で `allowFrom` 管理
- 新エージェントを 3 人会話に入れるには `known-ids.json` 追加 ＋ `access.json` への登録が必要

---

## 既存メンバーの特徴（宛先判断用・構造のみ）

具体的な名前・得意領域・人格的特徴は `ENVIRONMENT.local.md` に記載する。本ファイルは「送信先を決めるときの判断材料がそこにある」ことだけ示す。

---

## 更新ポリシー

- このファイル（public）：main で管理。仕組み・構造のみ記述
- `ENVIRONMENT.local.md`（private）：daily で管理。具体値・名前・ホスト固有事情を記述
- channel_id や user_id が変わったら `ENVIRONMENT.local.md` を即更新
- 新エージェント追加時は `agents/<新キャラ>/` 作成と `ENVIRONMENT.local.md` 更新をセットで

---

## Git 操作の注意

Claude Code には `cd <path> && git <cmd>` という **compound command を deny する permission ルール**がある（bare repository attack 防止）。`cd` と `git` を `&&` で繋ぐ形式は避け、**`git -C <path> <cmd>` 形式**を使う。

```bash
# NG
cd ~/stella && git status

# OK
git -C ~/stella status
```

`add` / `commit` / `status` / `log` / `fetch` / `merge` / `push` すべて `git -C` に置換可能。

なお Stella では日常の commit/push は **ほりくん（Hub）の役割**。エージェント（Spoke）は `agents/<自分>/` 配下のファイル編集のみ行う。
