# 第7回 解答

## 演習

<!-- アカウント ID・メールアドレス・トークン・パスワード・画面の URL は書かないでください。`aws sts get-caller-identity` の `Arn` にはメールアドレスが含まれるので貼りません。plan は、problem.md の STEP 3 の手順 5 のコマンド（`terraform show -no-color day7.tfplan | sed ...`）の結果から貼ります。終わらなかった STEP は、空欄のままでかまいません。 -->

- STEP 3 の plan の最後の行：`Plan: 36 to add, 0 to change, 0 to destroy.`
- STEP 3 の plan のうち、`aws_lambda_function.chat` のブロック（`# aws_lambda_function.chat will be created` の行から、対応する `}` まで）：

```text
  # aws_lambda_function.chat will be created
  + resource "aws_lambda_function" "chat" {
      + architectures                  = (known after apply)
      + arn                            = (known after apply)
      + code_sha256                    = (known after apply)
      + filename                       = "./.build/chat_lambda.zip"
      + function_name                  = "simplechat-chat"
      + handler                        = "index.lambda_handler"
      + id                             = (known after apply)
      + invoke_arn                     = (known after apply)
      + last_modified                  = (known after apply)
      + memory_size                    = 128
      + package_type                   = "Zip"
      + publish                        = false
      + qualified_arn                  = (known after apply)
      + qualified_invoke_arn           = (known after apply)
      + region                         = "us-east-1"
      + reserved_concurrent_executions = -1
      + response_streaming_invoke_arn  = (known after apply)
      + role                           = (known after apply)
      + runtime                        = "python3.14"
      + signing_job_arn                = (known after apply)
      + signing_profile_version_arn    = (known after apply)
      + skip_destroy                   = false
      + source_code_hash               = "brxEawySDbKyPxuBaYHMWxOTTst568fAsfmeVyulcu0="
      + source_code_size               = (known after apply)
      + tags_all                       = {
          + "Environment" = "Dev"
          + "ManagedBy"   = "Terraform"
          + "Project"     = "simplechat"
        }
      + timeout                        = 30
      + version                        = (known after apply)

      + environment {
          + variables = {
              + "MODEL_ID"                = "us.amazon.nova-lite-v1:0"
              + "SHARED_BEDROCK_ROLE_ARN" = "arn:aws:iam::<ACCOUNT_ID>:role/simplechat-shared-bedrock"
            }
        }

      + ephemeral_storage (known after apply)

      + logging_config (known after apply)

      + tracing_config (known after apply)
    }
```

- STEP 4 の apply の最後の行：`Apply complete! Resources: 36 added, 0 changed, 0 destroyed.`
- STEP 4 の `cloudfront_distribution_id`：`E5IC05L5Y8SV0`
- STEP 5 のログイン前の API の結果（`curl` の 1 行目）：`HTTP/2 401`
- STEP 5 の Lambda のログ（STEP 5 の手順 7 のコマンドで表示された行）：

```text
2026-12-13T17:35:54.208000+00:00 2026/12/13/[$LATEST]2aa748dc9ed64383b28d6c0409bbfa0c Using model: us.amazon.nova-lite-v1:0
2026-12-13T17:35:55.061000+00:00 2026/12/13/[$LATEST]2aa748dc9ed64383b28d6c0409bbfa0c Bedrock response: {"output": {"message": {"content": [{"text": "Hello! How can I assist you today? If you have any questions or need information on a particular topic, feel free to let me know. Whether it's about science, technology, history, or something else, I'm here to help."}], "role": "assistant"}}, "stopReason": "end_turn", "usage": {"inputTokens": 2, "outputTokens": 52, "totalTokens": 54, "cacheReadInputTokenCount": 0, "cacheWriteInputTokenCount": 0}}
2026-12-13T17:35:55.069000+00:00 2026/12/13/[$LATEST]2aa748dc9ed64383b28d6c0409bbfa0c REPORT RequestId: 776efeb9-6aed-4d7d-9db8-67a96c2696fb	Duration: 2622.34 ms	Billed Duration: 2954 ms	Memory Size: 128 MB	Max Memory Used: 90 MB	Init Duration: 331.46 ms
```

- 気づき・疑問：ログインせずに API を呼ぶと、Lambda まで届かずに API Gateway が 401 を返した（ログにも出ない）。招待メール（仮パスワード）は迷惑メールに入りやすく、期限 7 日を過ぎたため `admin-create-user --message-action RESEND` で送り直してからログインした。

## 宿題

<!-- 基礎・実装・発展1・発展2の順に進め、できたところまで書いて提出します。 -->

- どこまで進んだか：基礎
- やったこと：演習の STEP 1〜5 をローカルの Linux（Codespaces ではなく、mise で入れた Terraform 1.17.3・AWS CLI 2.43.3）で行い、ログ・公開範囲・構成を確かめて月額を試算した
- 基礎の記録（動作・公開範囲・構成・月額試算。実装・発展1・発展2 は下の欄に書きます）：
  - 動作：2026-12-13 17:35 UTC に画面から質問し、ログで `Using model: us.amazon.nova-lite-v1:0` を確認。`usage` は入力 2・出力 52 トークン。Lambda の実行時間は 2,622 ms（課金 2,954 ms、初回起動 331 ms）、メモリは 128 MB 中 90 MB。自分のアカウントの Bedrock で動き、共有の Bedrock への切り替え（`Switching`）は起きていない
  - 公開範囲：
    - 画面の URL（CloudFront）は誰でも開ける（ログイン画面と JS/CSS が返る。S3 は直接公開せず、CloudFront の OAC 経由でだけ読める）
    - API（`POST /chat`）は Cognito のトークンが必要（`authorization = "COGNITO_USER_POOLS"`）。ログインしないと 401 で、Lambda も Bedrock も呼ばれない。CORS 用の `OPTIONS` だけは認証なし
    - サインアップは誰もできない（`allow_admin_create_user_only = true`）。ログインできるのは `allowed_emails` に書いて Terraform が作ったユーザーだけ
  - 構成（`terraform state list` から、管理しているリソース 36 個を役割ごとに分けた）：
    | 役割 | リソース |
    |---|---|
    | 画面の配信（CDN） | `aws_cloudfront_distribution.website`、`aws_cloudfront_origin_access_control.website` |
    | 画面ファイルの保存 | `aws_s3_bucket.website`（と `_policy`・`_public_access_block`・`_cors_configuration`）、`aws_s3_object.index_html`・`config_js`・`frontend[...]`（2 個） |
    | 利用者の認証 | `aws_cognito_user_pool.chatbot`、`aws_cognito_user_pool_client.chatbot`、`aws_cognito_user.allowed[0]` |
    | API の入口 | `aws_api_gateway_rest_api.chatbot`、`_resource.chat`、`_method`・`_integration`（`chat_post` と `options`）、`_authorizer.cognito`、`_deployment.chatbot`、`_stage.prod`、`_gateway_response.cors`、`aws_lambda_permission.api_gateway` |
    | アプリの処理 | `aws_lambda_function.chat`、`aws_iam_role.chat_lambda`、`aws_iam_role_policy_attachment.chat_lambda_basic` |
    | 回答の生成 | `aws_iam_role_policy.chat_lambda_bedrock`（`bedrock:InvokeModel*` と共有ロールの `sts:AssumeRole`）。Bedrock 自体はリソースを作らず、Lambda の環境変数 `MODEL_ID` で指定 |
    | ログ | `aws_cloudwatch_log_group.chat_lambda` |
  - 月額試算（推論だけ。単価は Amazon Nova Lite のオンデマンドで、入力 $0.06・出力 $0.24 / 100 万トークンとした。2026-12-14 に AWS のブログ記事で確認した値で、料金ページでは確かめきれていない）：
    - 前提：利用者 100 人 × 1 日 10 回 × 20 日 = 20,000 回/月
    - ログの 1 回（入力 2・出力 52）のまま：20,000 ×（2 × $0.06 + 52 × $0.24）/ 1,000,000 ≒ **$0.25/月**
    - ただし今回の入力は「Hello」の 1 回だけで、システムプロンプトもない。会話を続けると履歴が入力に積み上がるので、1 回あたり入力 500・出力 300 と仮定すると、20,000 ×（500 × $0.06 + 300 × $0.24）/ 1,000,000 ≒ **$2.04/月**
    - 推論より、Lambda（20,000 回 × 約 3 秒 × 128 MB）・API Gateway（REST、20,000 回）・CloudFront・CloudWatch Logs のほうが目立つことはありうるが、どれも利用量に比例し、この規模ではいずれも月数ドル以下の見込み（無料利用枠の条件は別途確認が必要）。固定費のかかる WAF は入れていない
- AI ツールを使った箇所と、自分で確かめた範囲：Claude Code に、コマンドの実行（SSO の設定、state バケットの作成、plan・apply、401 の確認、ログの取得）と、この記録の下書きを任せた。plan の中身（作成だけで 36 個、Lambda の権限）は確認してから apply した。`terraform.tfvars` は自分で書き、画面からのログインと質問は自分で行った
- 気づき・疑問：この構成は使った分だけ払うサービスばかりなので、誰も使わなければほぼ 0 円になる。逆に、認証がない LLM の API を公開すると、使われた分だけ料金が増えるので、API に Cognito をかけていることが重要だと分かった

### 実装 の記録

<!-- 実装まで進んだら書きます。 -->

- 変更したところと理由：
- plan の差分（最後の行と、変わるリソース）：
- 変更の前後の結果（同じ質問での違い）：
- 戻し方と、戻した結果：

### 発展1 の記録

<!-- 発展1 まで進んだら書きます。API キーは書きません。 -->

- 接続先と、使ったモデル：
- API の仕様（認証・リクエストとレスポンスの形）：
- API キーの渡し方：
- 観測した失敗と、その原因・修正の根拠：
- 動作の結果（Lambda のログなど）：
- 元に戻した結果（発展2 に進む場合。plan の最後の行と、ログの `Using model:`）：

### 発展2 の記録

<!-- 発展2 まで進んだら書きます。plan やログは、必要な部分を貼り付けてかまいません（アカウント ID・メールアドレスは伏せます。plan は STEP 3 の手順 5 のコマンドの結果から貼ります）。 -->

- 2-1 判断の基準（Green を出す前に決めたもの）：
- 2-1 Green の変更：
- 2-1 各段階の plan の最後の行（エイリアス化・カナリア・切り替え・切り戻し）：
- 2-1 カナリアの結果（バージョンごとの回数、ログで見た違い）：
- 2-1 切り替えたか、切り戻したか、その理由：
- 2-1 切り戻しにかかった時間：
- 2-1 Terraform を通さずに切り戻したときの plan と、どちらにそろえたか：
- 2-2 使った AI と、指示（貼り付け）：
- 2-2 ① デプロイの報告と、自分の判断：
- 2-2 ② カナリアの状況の報告と、自分の判断：
- 2-2 ③ 切り替えの報告と、自分の判断：
- 2-2 AI の誤り・ルールに反した動き、自分で行った 2-1 との違い：

## 片付け

<!-- 宿題まで書き終え、もう AWS を使わないと決めたときに片付けて、この欄を書いて push します。
     期限を過ぎても発展を続ける場合は「後で行う」を選んで予定の時期を書き、片付けたらこの欄を書き直して push します。 -->

- 片付けの状況：済（2026-12-14。`terraform plan -destroy` で `36 to destroy` だけであることを確かめてから実行。そのあと AWS CLI で S3・CloudFront・Lambda・API Gateway・Cognito・CloudWatch Logs に simplechat のリソースが残っていないことを確認した。発展1 は行っていないので、Secrets Manager のシークレットはない）
- `terraform destroy` の最後の行：`Destroy complete! Resources: 36 destroyed.`
- state 用のバケットの削除（`delete-state-bucket.sh` の最後の行。バケット名に含まれるアカウント ID は伏せます）：`バケット simplechat-tfstate-<ACCOUNT_ID>-us-east-1 を削除しました。`
