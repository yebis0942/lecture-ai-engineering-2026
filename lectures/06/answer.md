# 第6回 解答

## 演習

<!-- [tool call] の行は、表示された行をそのまま貼り付けてください。終わらなかった STEP は、空欄のままでかまいません。 -->

- STEP 1 のツールの名前：
- STEP 2 の [tool call]：
- STEP 3 の [tool call]：
- STEP 4 の [tool call]：
- 気づき・疑問：

## 宿題

<!-- 基礎・実装・発展のどれか1つに取り組めば完了です。 -->

- 取り組んだレベル：発展
- やったこと：
  - 普段使っている Claude Code（v2.1.332）を選び、MCP サーバーの設定方法を公式ドキュメントで調べた（調べた日：2026-11-30）
    - 参照した URL：https://code.claude.com/docs/en/mcp
  - 調べた内容を確かめるため、演習の用語集サーバー（`uv run python -m app.mcp_server`）と AWS Knowledge サーバー（`https://knowledge-mcp.global.api.aws`）を、`claude mcp add` で実際に Claude Code に登録した
  - 書き込まれた設定ファイルの中身と `claude mcp list` の表示を見て、演習の `app/mcp_servers.json` と比べた
- 結果：

  | 調べること | Claude Code | 演習（`app/mcp_servers.json`） |
  |---|---|---|
  | 設定を書く場所 | `claude mcp add` で書くか、ファイルを直接編集する。スコープによって保存先が違う。project はリポジトリ直下の `.mcp.json`、local と user は `~/.claude.json` | `app/mcp_servers.json` の 1 ファイルだけ |
  | コマンドで起動する書き方 | `claude mcp add glossary -- uv run python -m app.mcp_server`。`.mcp.json` には `{"type": "stdio", "command": "uv", "args": ["run", "python", "-m", "app.mcp_server"], "env": {}}` と書かれた | `{"command": "uv", "args": [...]}`。`type` は書かない |
  | URL で接続する書き方 | `claude mcp add --transport http aws-knowledge https://knowledge-mcp.global.api.aws`。`.mcp.json` には `{"type": "http", "url": "..."}` と書かれた。SSE（`--transport sse`）もあるが非推奨 | `{"url": "https://..."}`。`type` は書かない |
  | 有効になる範囲 | local（既定）はそのプロジェクトの自分だけ、project は `.mcp.json` を commit すればリポジトリの全員、user は自分の全プロジェクト | このリポジトリのエージェント（`app/mcp_agent.py`）だけ |

  - 演習の JSON をそのまま `.mcp.json` に置くと、`"command"` の `glossary` は読み込まれた。`"url"` だけの `aws` は読み飛ばされ、`claude mcp list` に `MCP server "aws" has a "url" but no "type"; add "type": "http" (or "sse" / "ws") to this entry` という警告が出た
  - project スコープ（`.mcp.json`）のサーバーは、最初は `⏸ Pending approval (run `claude` to approve)` と表示されて接続されない。local スコープで登録した場合は、すぐ `✔ Connected` になった
  - `claude -p` から用語集サーバーを使わせると、ツールは `mcp__glossary__search_glossary` という名前で呼ばれ、「MCP」の意味を用語集から答えた
- 気づき・疑問：
  - 演習のエージェントは「`url` があれば HTTP、なければコマンド」と、キーの有無で接続方法を決めている。Claude Code は `type` を明示させる。コマンドの場合だけ、省略すると stdio として扱う。HTTP・SSE・WebSocket と URL の接続方法が複数あるので、URL だけでは決められないためだと思う
  - ツール名の付け方も違う。演習ではサーバー名を前に付けて `glossary_search_glossary`、Claude Code では `mcp__glossary__search_glossary` だった。どちらも、複数のサーバーで同じツール名がぶつからないようにする工夫だと分かった
  - リポジトリに置いた `.mcp.json` は、承認するまで動かない。clone しただけで任意のコマンドが起動されないようにするための安全策だと思う。演習の `mcp_servers.json` は書いてあればすぐ起動するので、知らない人のリポジトリでは中身を確認してから実行したほうがよい
  - local スコープの設定は、git worktree で別の場所に checkout しても元のリポジトリのパスに紐づいていた。同じプロジェクトの worktree では共有されるようだ
  - 調べるときと確かめるときに AI ツール（Claude Code）を使った。表の内容は、実際に設定を書き込み、`claude mcp list` などの表示で確かめたものだけにした
