# Stella

**マルチエージェント環境のオープンソース・フレームワーク**

Stella は、1 人のユーザーが複数の Claude Code エージェント（キャラクター）と共同作業するためのフレームワークです。各エージェントは独立した persona・memory を持ちながら、共通の skills / knowledge / template を共有します。

---

## 特徴

- **Hub-Spoke 設計**：ユーザーを唯一の commit/push 担当（Hub）に集中させ、エージェント（Spoke）は自領域のファイル編集に専念
- **ディレクトリ分離**：branch ではなくディレクトリでキャラクター間を隔離。新キャラ追加はディレクトリ作成だけ
- **Public / Private 二層 Git**：フレームワーク本体は OSS として公開、各ホストの persona/memory は private リポジトリに閉じる
- **共有即時性**：skills / knowledge の更新は commit/push なしでも全キャラから可視
- **多重防御**：client-side フック（pre-commit / pre-push）+ server-side CI で private 内容の流出を構造的に防ぐ

---

## ディレクトリ構成

```
~/stella/
├── README.md / LICENSE / SOUL_BASE.md / ENVIRONMENT.md
├── ENVIRONMENT.local.md       # 具体値（private、daily branch のみ）
├── template/                  # 新エージェント立ち上げ一式
├── skills/                    # 共有スキルライブラリ
├── knowledge/                 # 共有ナレッジ
├── workspace/                 # エージェント間の一時共有（非追跡）
└── agents/<エージェント名>/   # 各エージェントの private 領域（daily branch のみ）
```

---

## Quick Start（別ホストへのセットアップ）

### 前提
- macOS または Linux
- Git
- [Claude Code](https://claude.com/claude-code) CLI がセットアップ済み

### 手順

```bash
# 1. public stella を clone
git clone https://github.com/<user>/stella.git ~/stella
# または SSH:
# git clone git@github.com:<user>/stella.git ~/stella

# 2. フック有効化（pre-commit / pre-push を .githooks/ 経由で使う）
chmod +x ~/stella/.githooks/pre-commit ~/stella/.githooks/pre-push
git -C ~/stella config core.hooksPath .githooks

# 3. pre-push の upstream 判定用に public URL を宣言
git -C ~/stella config stella.public-url https://github.com/<user>/stella.git

# 4. GitHub で private リポジトリ stella_<ホスト名> を作成（空でよい）

# 5. ローカル remote を再構成
git -C ~/stella remote rename origin upstream
git -C ~/stella remote add origin git@github.com:<user>/stella_<ホスト名>.git

# 6. daily ブランチを派生
git -C ~/stella checkout -b daily main

# 7. 新エージェントを追加
#    詳細は template/SETUP.md を参照
cp -r ~/stella/template ~/stella/agents/<エージェント名>
cd ~/stella/agents/<エージェント名>
for f in *.md.template; do mv "$f" "${f%.template}"; done
mv memory/MEMORY.md.template memory/MEMORY.md
# 各 .md のプレースホルダ {{...}} を埋める

# 8. ENVIRONMENT.local.md を作成（Discord の chat_id、参加メンバー表など）

# 9. daily に commit & push
git -C ~/stella add agents ENVIRONMENT.local.md
git -C ~/stella commit -m "agent(<エージェント名>): initialize"
git -C ~/stella push -u origin daily
git -C ~/stella push -u origin main

# 10. エージェント起動
cd ~/stella/agents/<エージェント名> && claude
```

---

## 運用フロー

- **日常作業**：エージェントは `agents/<自分>/` 配下のファイルを編集するだけ
- **バックアップ**：ユーザーが `daily` ブランチに commit して `origin` に push
- **機能改善の還元**：`daily` で貯めた `feat(...)` / `docs(...)` / `fix(...)` 系 commit を `main` に cherry-pick → upstream（public stella）へ PR 経由で push

詳細は `knowledge/stella-architecture.md`（後日整備）と `template/SETUP.md` を参照。

---

## ブランチ戦略

| ブランチ | 用途 |
|---|---|
| `main` | public `stella` と同期するクリーンな機能本体のみ |
| `daily` | ホスト固有データ（`agents/`, `*.local.md`）＋進行中作業 |

`main` には `agents/` や `*.local.md` を含めない（pre-commit フックで検査）。`upstream`（public）への push は `main:feature/<任意>` のみ許可（pre-push フックで検査）、PR 経由で merge。

---

## Commit 規約（cherry-pick 運用を支える）

| prefix | 対象 | main 行き |
|---|---|---|
| `feat(skills):` | skills/ 配下の新機能 | ○ |
| `feat(template):` | template/ 配下の改善 | ○ |
| `feat(core):` | SOUL_BASE.md 等の枠組み | ○ |
| `docs(knowledge):` | knowledge/ 追加・更新 | ○ |
| `docs:` | README / ENVIRONMENT.md | ○ |
| `fix:` | バグ修正 | 文脈次第 |
| `agent(<名前>):` | agents/<名前>/ 配下の更新 | × (daily only) |
| `memory(<名前>):` | memory 更新 | × (daily only) |
| `env:` | *.local.md 更新 | × (daily only) |

`main` 候補の抽出：

```bash
git -C ~/stella log main..daily --oneline -E --grep='^(feat|docs|fix|chore)(\([^)]+\))?:'
```

---

## License

MIT License — 詳細は [LICENSE](./LICENSE) 参照。

---

## Further Reading

- [`template/SETUP.md`](./template/SETUP.md) — 新エージェント立ち上げ手順
- [`SOUL_BASE.md`](./SOUL_BASE.md) — 全エージェント共通行動指針
- [`ENVIRONMENT.md`](./ENVIRONMENT.md) — 環境リファレンス（構造）
- `knowledge/stella-architecture.md` — 全体アーキテクチャ仕様（後日整備）
