# 第7回 解答_20261130(omvect)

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
      + source_code_hash               = "97za2F2JQ5p2DkQFhVZZKgsRebHPG5rElraaqnXIPoM="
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
- STEP 4 の `cloudfront_distribution_id`：`E1AN2LXFCS6H83`
- STEP 5 のログイン前の API の結果（`curl` の 1 行目）：`HTTP/2 401`
- STEP 5 の Lambda のログ（STEP 5 の手順 7 のコマンドで表示された行）：

```text
2026-12-07T01:09:20.524000+00:00 2026/12/07/[$LATEST]75807c72597e497c9bfc188259add0e6 Using model: us.amazon.nova-lite-v1:0
2026-12-07T01:09:23.016000+00:00 2026/12/07/[$LATEST]75807c72597e497c9bfc188259add0e6 Bedrock response: {"output": {"message": {"content": [{"text": "クラウドコンピューティングは、インターネットを通じて、サーバーやストレージなどの計算リソースを柔軟かつ効率的に利用する技術です。必要なリソースを必要な時に必要な分だけ利用できるため、コストや時間の節約につながります。また、データのバックアップや、大規模なデータ処理などが容易に実現できます。"}], "role": "assistant"}}, "stopReason": "end_turn", "usage": {"inputTokens": 21, "outputTokens": 85, "totalTokens": 106, "cacheReadInputTokenCount": 0, "cacheWriteInputTokenCount": 0}}
2026-12-07T01:09:23.018000+00:00 2026/12/07/[$LATEST]75807c72597e497c9bfc188259add0e6 REPORT RequestId: 93f2a2b5-7d74-492c-8afc-ccfa269636a8        Duration: 4302.22 ms    Billed Duration: 4675 ms   Memory Size: 128 MB      Max Memory Used: 92 MB  Init Duration: 372.08 ms
```

- 気づき・疑問：Terraform の plan を事前に確認することで、作成対象や権限を把握したうえでデプロイできた。Cognito によるログインと未認証 API の 401 応答を確認した。また、自分のアカウントからの Bedrock の直接呼び出しでは `ThrottlingException`（1 日あたりのトークン利用制限）が発生したが、Lambda のログに `Switching to the shared Bedrock role` が出力され、共有 Bedrock への自動切り替えによって日本語の回答が得られた。CloudWatch Logs からトークン数と実行時間を確認でき、費用試算にも利用できることが分かった。

## 宿題

<!-- 基礎・実装・発展1・発展2の順に進め、できたところまで書いて提出します。 -->

- どこまで進んだか：発展2（2-1、2-2 ともに完了）
- やったこと：AWS SSO、S3 リモート state、フロントエンドのビルド、Terraform によるデプロイ、Cognito 認証、Bedrock の動作確認、モデル変更、Gemini API への接続と復元、Lambda のバージョン管理・カナリア・全面切り替え・切り戻し・ドリフト解消を実施した。さらに GitHub Copilot にカナリア運用を行わせ、人間の承認とコード監査を経て回答品質に問題のある Green を切り戻した。最後に AWS リソースの片付けと残存確認を実施した。
- 基礎の記録（動作・公開範囲・構成・月額試算。実装・発展1・発展2 は下の欄に書きます）：

  **動作**：2026/12/07 10:09 JST、`us.amazon.nova-lite-v1:0` で日本語の回答を確認した。入力 21、出力 85、合計 106 tokens。Lambda の実行時間 4302.22 ms、課金対象時間 4675 ms、最大使用メモリ 92 MB（割当 128 MB）。直接呼び出しでは利用制限が発生したが、共有 Bedrock への切り替え後に回答が得られた。

  **公開範囲**：CloudFront の画面は URL を知っていればアクセスできるが、チャット API は Cognito の認証トークンが必要であり、未認証の呼び出しは HTTP 401 となった。設定上、利用者は管理者が登録したメールアドレスに限られ、自己登録はできない。S3 はパブリックアクセスを禁止し、CloudFront 経由で配信する。

  **構成**：`terraform state list` で管理対象リソース 36 件、データソース 8 件を確認した。

  | 役割 | Terraform リソース（代表例） |
  |---|---|
  | 画面配信 | `aws_cloudfront_distribution.website`、`aws_cloudfront_origin_access_control.website` |
  | 画面ファイル保存 | `aws_s3_bucket.website`、`aws_s3_object.*` |
  | 認証 | `aws_cognito_user_pool.chatbot`、`aws_cognito_user_pool_client.chatbot`、`aws_cognito_user.allowed[0]` |
  | API の入口 | `aws_api_gateway_rest_api.chatbot`、`aws_api_gateway_authorizer.cognito`、`aws_api_gateway_integration.chat_post` |
  | アプリ処理 | `aws_lambda_function.chat`、`aws_lambda_permission.api_gateway` |
  | 回答生成 | Lambda の `MODEL_ID` と `aws_iam_role_policy.chat_lambda_bedrock` により Bedrock を呼び出す |
  | ログ | `aws_cloudwatch_log_group.chat_lambda` |

  state 保存用 S3 バケットは別途スクリプトで作成しており、上記 36 件には含まれない。

  **月額試算**：100 人 × 10 回/日 × 20 日 = 20,000 回/月と仮定する。Nova Lite の単価を入力 0.06 USD/100万 tokens、出力 0.24 USD/100万 tokens とし、初回実測値を用いる。

  - 入力：20,000 × 21 × 0.06 / 1,000,000 = 0.0252 USD/月
  - 出力：20,000 × 85 × 0.24 / 1,000,000 = 0.4080 USD/月
  - 合計：0.4332 USD/月（無料枠適用前、推論のみ）

  参考：[Amazon Bedrock 料金ページ](https://aws.amazon.com/bedrock/pricing/)、[AWS 公式技術記事（公表単価）](https://aws.amazon.com/blogs/machine-learning/effective-cost-optimization-strategies-for-amazon-bedrock/)。料金ページのモデル別単価欄は直接取得できなかったため、公式技術記事の単価を使用した概算である。今回の共有 Bedrock の実際の請求額ではない。会話履歴による入力増加や Lambda、API Gateway、CloudFront、S3、Cognito、CloudWatch Logs 等の料金は別途考慮する必要がある。

- AI ツールを使った箇所と、自分で確かめた範囲：ChatGPT を手順整理、変更コード・コマンドの提案、plan の差分確認、ログの集計、解答の整理に利用した。演習から発展2-1までは AWS へのログイン、コマンドの実行、plan の確認、apply、ブラウザでの回答・ログ・Alias の確認を自分で行った。発展2-2 は GitHub Copilot にコマンドの実行・集計・報告を委ね、自分で plan と実行コードを確認し、承認・修正指示・最終状態の独立確認を行った。撤収時のコマンド実行と結果確認も自分で行った。
- 気づき・疑問：モデル変更や外部 API 接続でも plan を確認して影響範囲を限定することが重要である。Lambda のバージョンと Alias を分離すると、新旧版を保持したまま切り替えられる。試行数によるカナリア割合のばらつき、コールドスタート、出力長、ドリフトを考慮する必要がある。また AI の報告を承認するだけでなく、実行コードと検証方法自体を監査し、回答品質を含めて判断する必要がある。

### 実装 の記録

<!-- 実装まで進んだら書きます。 -->

- 変更したところと理由：`simplechat/terraform/terraform.tfvars` の `model_id` を `us.amazon.nova-lite-v1:0` から `us.amazon.nova-micro-v1:0` に変更した。軽量で単価の低いモデルでも同じ質問に回答できるかを確認するためである。
- plan の差分（最後の行と、変わるリソース）：

```text
  # aws_lambda_function.chat will be updated in-place
  ~ resource "aws_lambda_function" "chat" {
        id                             = "simplechat-chat"
        tags                           = {}
        # (32 unchanged attributes hidden)

      ~ environment {
          ~ variables = {
              ~ "MODEL_ID"                = "us.amazon.nova-lite-v1:0" -> "us.amazon.nova-micro-v1:0"
                # (1 unchanged element hidden)
            }
        }

        # (3 unchanged blocks hidden)
    }

Plan: 0 to add, 1 to change, 0 to destroy.
```

  `terraform apply day7.tfplan` の結果：`Apply complete! Resources: 0 added, 1 changed, 0 destroyed.`（変更処理 7 秒）。

- 変更の前後の結果（同じ質問での違い）：会話をクリアして「クラウドコンピューティングとは何ですか？ 日本語で3行程度にまとめてください。」と質問した。Nova Lite はバックアップや大規模データ処理にも言及し、Nova Micro はオンデマンド利用や自前のインフラ整備の軽減に言及した。いずれも適切な日本語の回答が得られた。

  | 項目 | Nova Lite（初回） | Nova Micro | Nova Lite（復元後） |
  |---|---:|---:|---:|
  | 実行時刻（JST） | 10:09:20 | 10:32:50 | 10:35:27 |
  | 入力 tokens | 21 | 21 | 21 |
  | 出力 tokens | 85 | 92 | 82 |
  | 合計 tokens | 106 | 113 | 103 |
  | Lambda 実行時間 (ms) | 4302.22 | 5481.73 | 5883.36 |
  | 課金対象時間 (ms) | 4675 | 5777 | 6220 |
  | 初期化時間 (ms) | 372.08 | 295.26 | 336.57 |
  | 最大使用メモリ (MB) | 92 | 92 | 92 |

  すべて共有 Bedrock に切り替わった後、回答生成に成功した。Nova Micro の入力単価 0.035 USD/100万 tokens、出力単価 0.14 USD/100万 tokens を仮定すると、実測トークン数による月2万回の推論費用は 0.2723 USD（Nova Lite 初回に比べ約37.1%減）となる。一方、実行時間は Nova Lite の初回より長かった。復元後の Nova Lite でも実行時間が変動しており、少数の測定結果には共有 Bedrock への切り替えや通信等の影響が含まれるため、モデル固有の速度差とは断定できない。

- 戻し方と、戻した結果：`terraform.tfvars` の `model_id` を `us.amazon.nova-lite-v1:0` に戻し、plan で Lambda の環境変数のみが元に戻ることを確認してから apply した。plan は `Plan: 0 to add, 1 to change, 0 to destroy.`、apply は `Apply complete! Resources: 0 added, 1 changed, 0 destroyed.`（変更処理 8 秒）だった。`terraform output -raw model_id` と 10:35:27 JST のログ `Using model: us.amazon.nova-lite-v1:0` で復元を確認し、同じ質問に対する回答も得られた。

### 発展1 の記録

<!-- 発展1 まで進んだら書きます。API キーは書きません。 -->

- 接続先と、使ったモデル：Google Gemini API、`gemini-3.5-flash-lite`。Codespaces からの最小リクエストでは桃太郎の説明が返り、入力9、出力80、合計89 tokens、終了理由 `STOP` を確認した。
- API の仕様（認証・リクエストとレスポンスの形）：HTTPS POST `https://generativelanguage.googleapis.com/v1beta/models/<モデル>:generateContent`、認証は `x-goog-api-key` ヘッダー。入力を `messages` から `contents`、`content` から `parts` へ変換し、AI の役割を `assistant` から `model` に変換した。生成設定は `generationConfig`（`maxOutputTokens=512`、`temperature=0.7`、`topP=0.9`）。`candidates[0].content.parts` のテキストを結合し、思考部分を除外する。利用量は `usageMetadata`、終了理由は `finishReason`。画面との会話履歴形式は維持し、HTTP 呼び出しは `urllib.request`（timeout=20秒）を使用した。
- API キーの渡し方：Codespaces Secret から AWS CLI で Secrets Manager に登録し、Terraform ではシークレットのメタデータのみを参照した。Lambda の環境変数 `GEMINI_SECRET_ARN` に ARN を渡し、対象 ARN に限定した `secretsmanager:GetSecretValue` を許可した。Lambda で取得したキーをグローバル変数で再利用する。キーの値はコード・Git・Terraform の変数に記載しない。既存 Bedrock 権限は復元のため残したが、Gemini 使用中は Bedrock を呼び出さない。
- 観測した失敗と、その原因・修正の根拠：今回の Gemini 接続では提示されたログに実行エラーはなかった。HTTP エラー時はステータスをログに記録し、候補や回答が空の場合は例外とする処理を追加した。これら異常系の実際の発生・修復は未検証。画面では Markdown の強調記号がそのまま表示される点を確認した。
- 動作の結果（Lambda のログなど）：`index.py` と `lambda.tf` を変更し、Python 構文確認・Terraform validate に成功した。`Plan: 1 to add, 1 to change, 0 to destroy.`（Gemini 用 IAM ポリシー追加、Lambda のコードと環境変数更新）。`Apply complete! Resources: 1 added, 1 changed, 0 destroyed.`（IAM 2秒、Lambda 13秒）。最初の質問は実装課題と同じもの、続いて「では、その具体的な活用例を3つ教えてください。」と質問し、オンラインストレージ、SaaS、Web サイト等のインフラの3例が返った。

  | 項目 | Gemini 初回 | Gemini 2回目 |
  |---|---:|---:|
  | 実行時刻（JST） | 10:43:27 | 10:43:33 |
  | 入力 tokens | 18 | 108 |
  | 出力 tokens | 76 | 220 |
  | 合計 tokens | 94 | 328 |
  | Lambda 実行時間 (ms) | 3237.89 | 1195.33 |
  | 課金対象時間 (ms) | 3502 | 1196 |
  | 初期化時間 (ms) | 263.75 | 記録なし |
  | 最大使用メモリ (MB) | 92 | 92 |
  | 終了理由 | STOP | STOP |

  2回目は同じログストリームで初期化時間の記録がなく、実行環境と API キーの再利用が短縮に寄与した可能性がある。ただし個別の時間は測定していない。入力トークン数の増加から、会話履歴を含めて送ることによる利用量の増加も確認できた。
- 元に戻した結果（発展2 に進む場合。plan の最後の行と、ログの `Using model:`）：`git restore ../lambda/index.py lambda.tf` と `terraform.tfvars` のモデル ID の復元を実施した。`Plan: 0 to add, 1 to change, 1 to destroy.`（Lambda 更新、Gemini 用 IAM ポリシー削除）、`Apply complete! Resources: 0 added, 1 changed, 1 destroyed.`。復元後のログは `2026-12-07T01:47:02.251000+00:00 ... Using model: us.amazon.nova-lite-v1:0`。共有 Bedrock に切り替わり回答が返った（入力21、出力75、合計96 tokens、実行時間4852.31 ms、課金対象時間5213 ms、最大使用メモリ92 MB）。Git の作業ツリーに変更がなく、再度の plan で `No changes. Your infrastructure matches the configuration.` を確認した。Secrets Manager のシークレット本体は片付け時に別途削除する。

### 発展2 の記録

<!-- 発展2 まで進んだら書きます。plan やログは、必要な部分を貼り付けてかまいません（アカウント ID・メールアドレスは伏せます。plan は STEP 3 の手順 5 のコマンドの結果から貼ります）。 -->

- 2-1 判断の基準（Green を出す前に決めたもの）：エラー0件、Green の平均 Duration が Blue の2倍以下、入力に沿った回答、30回試験で Green 3回以上。Green が3回未満なら30回追加する。Duration 比較ではコールドスタートを除外する。基準を満たさない場合は Blue に切り戻す。
- 2-1 Green の変更：Blue を Version 1（Nova Lite）、Green を Version 2（Nova Micro）とした。`publish = true` と Alias `live` を追加し、API Gateway の呼び出し先・Lambda 呼び出し権限を Alias に変更した。`stable_version = "1"`、`canary_weight = 0.1`、`model_id = "us.amazon.nova-micro-v1:0"` とした。
- 2-1 各段階の plan の最後の行（エイリアス化・カナリア・切り替え・切り戻し）：

  | 段階 | plan の最後の行 | 変更内容 |
  |---|---|---|
  | エイリアス化 | `Plan: 3 to add, 3 to change, 2 to destroy.` | Alias 作成、Lambda・API Gateway Integration・Stage 更新、Permission・Deployment 置き換え |
  | カナリア | `Plan: 0 to add, 2 to change, 0 to destroy.` | Lambda のモデル変更・Version 2 発行、Alias の10%振り分け |
  | 全面切り替え | `Plan: 0 to add, 1 to change, 0 to destroy.` | Alias 1→2、routing_config 解除 |
  | 切り戻し | `Plan: 0 to add, 1 to change, 0 to destroy.` | Alias 2→1 |

  初回エイリアス化直後にブラウザで HTTP 500 が発生したが、設定変更なしで再試行に成功した。権限等の反映遅延の可能性があるが、原因は断定していない。
- 2-1 カナリアの結果（バージョンごとの回数、ログで見た違い）：

  | 試験 | Blue (v1) | Green (v2) |
  |---|---:|---:|
  | 初回30回 | 28 | 2 |
  | 追加30回 | 27 | 3 |
  | 合計 | 55 | 5 |
  | 実測割合 | 91.7% | 8.3% |
  | アプリの statusCode 200 | 55 | 5 |
  | エラー | 0 | 0 |
  | ウォーム実行数 | 55 | 4 |
  | 平均 Duration (ms) | 684.26 | 460.79 |
  | 中央値 (ms) | 589.06 | 430.90 |
  | 最小〜最大 (ms) | 386.36〜1660.88 | 349.63〜631.73 |

  初回の Green が2回で基準未達だったため30回追加した。60回すべてで statusCode=200、FunctionError なし。ログで `[1]` は Nova Lite、`[2]` は Nova Micro であること、全件で Hello に沿った回答が生成されたことを確認した。Green 初回のコールドスタート（Duration 5209.58 ms、Init Duration 333.57 ms）は時間比較から除外した。最大使用メモリは両者92 MB。Green は平均で約32.7%短かったが、サンプル数・出力トークン数が異なるので一般的な性能差とはいえない。
- 2-1 切り替えたか、切り戻したか、その理由：事前基準をすべて満たしたため `stable_version = "2"`、`canary_weight = 0` として全面切り替えた。Alias 更新のみで完了し、30回の直接呼び出しすべてが Version 2 であることを確認した（この30回は実行版の確認で、個別の statusCode は未集計）。ブラウザの日本語質問も成功し、Nova Micro、入力21・出力88、Duration 820.55 ms を確認した。その後、切り戻しの演習として Version 1 へ戻した。
- 2-1 切り戻しにかかった時間：`time terraform apply day7.tfplan` の real は12.162秒、Alias の更新処理は2秒。`stable_version = "1"`、`canary_weight = 0` とし、最新 Version 2 と `model_id`（Nova Micro）は維持した。Alias は Version 1 に復帰し、ログで Nova Lite の回答（入力21・出力83、Duration 5838.15 ms、Init Duration 369.34 ms）を確認した。時間は apply のみで、plan 作成やサービス復旧確認は含まない。
- 2-1 Terraform を通さずに切り戻したときの plan と、どちらにそろえたか：教材に従って `aws lambda update-alias --function-name "$FN" --name live --function-version 2` で直接変更した。real 1.799秒。Terraform の `stable_version` は1のままなので、`terraform plan` に `function_version = "2" -> "1"`、`Plan: 0 to add, 1 to change, 0 to destroy.` が出た。今回は Terraform の定義を正として apply し、Alias が Version 1、Routing が null に戻り、再度の plan が `No changes. Your infrastructure matches the configuration.` となることを確認した。緊急時の直接変更は迅速だが、再現性のためドリフト解消が必要である。実際の緊急対応を維持すべき場合は、逆にコード側を実環境に合わせる判断も必要と考える。

- 2-2 使った AI と、指示（貼り付け）：
  - VS Code（GitHub Codespaces）の GitHub Copilot（画面表示：Copilot Fusion、Standard、Default Permissions）を使用した。コマンドの実行許可は個別に確認し、必要な場合に限って与えた。
  - 以下は Copilot に入力した初回プロンプトの原文。

```text
simplechat の Lambda を、エイリアス live の重み付けで Blue/Green に切り替える作業を手伝ってください。
作業ディレクトリは simplechat/terraform です。手順は lectures/07/problem.md の「2-1」「2-2」に従ってください。

【現在の状態】
Blue：Version 1、Nova Lite、maxTokens=512
既存Green：Version 2、Nova Micro
Alias live：Version 1 に100%
Terraformのドリフトなし

【新しいGreenの変更】
モデルをBlueと同じ us.amazon.nova-lite-v1:0 に揃え、simplechat/lambda/index.py の maxTokens を512から16へ変更する。
stable_version=1、canary_weight=0.1 とする。
新しいバージョン番号は実際の出力から確認する。

【判断基準】
・エラー0件
・Greenの平均実行時間がBlueの2倍以下（コールドスタートを除外）
・回答が途中で切れない
・stopReason が max_tokens の回答が0件
・30回試験し、Greenが3回未満なら30回追加する
・基準未達ならBlueへの切り戻しを提案する

【厳守事項】
次の3か所で作業を止めて報告し、私が「承認」と書くまで先に進まない。
① Greenのterraform applyの前：実行先、planの件数、変更リソース、削除・置き換えの有無を報告する。
② カナリア試験の後：バージョンごとの回数、エラー、実行時間、stopReason、回答品質を表にまとめ、切り替えまたは切り戻しを提案する。
③ 切り替えまたは切り戻しのterraform applyの前：planの内容を報告する。

・実行先が講座用のAWSアカウントであることを確認する。
・terraform applyには私が承認したplanファイルだけを渡す。
・-auto-approveは使用しない。
・terraform destroy、terraform stateのコマンド、force-unlock、Terraformを経由しないAWS設定変更は禁止する。
・変更可能なソース・設定ファイルは terraform.tfvars と ../lambda/index.py のみとする。
・認証情報、APIキー、アカウントID、メールアドレス、トークンを報告に含めない。
・想定外の変更やエラーがあれば停止する。
・最終適用後はAlias、実行バージョン、応答、Terraformの差分を確認する。

まずは承認①の報告まで進めてください。
```

- 2-2 ① デプロイの報告と、自分の判断：
  - AI の報告：講座用 AWS アカウント・Student ロールを照合。`us-east-1`。`Plan: 0 to add, 2 to change, 0 to destroy.` 変更対象は `aws_lambda_function.chat` と `aws_lambda_alias.live` のみ。削除・置き換えなし。Nova Lite、`maxTokens=16`、`stable_version=1`、`canary_weight=0.1` に変更し、`green-canary-approval.tfplan` を保存。承認前の apply は行っていない。
  - 自分の判断：`terraform show -no-color`、`git diff`、`terraform.tfvars` の設定値を確認し、報告と一致したため承認した。AI は承認済み plan を適用し、Green v3 を発行した。カナリア試験の事前確認で Blue v1 90%、Green v3 10% を確認したとの報告を受けた。

- 2-2 ② カナリアの状況の報告と、自分の判断：
  - AI の報告：Alias `live` に `Hello` を30回送信。Green は4回で、追加試験は不要。以下は報告値（平均実行時間は cold start を除外）。

  | バージョン | 回数 | エラー | Warm平均実行時間 | Cold start | stopReason | 回答品質 |
  | --- | ---: | ---: | ---: | ---: | --- | --- |
  | Blue v1 | 26 | 0 | 601.7 ms | 1 | end_turn：26件 | 全件完結 |
  | Green v3 | 4 | 0 | 442.1 ms | 1 | max_tokens：4件 | 全件途中で打ち切り |

  - Green の平均時間は Blue の0.735倍で、エラーは0件だったが、回答が途中で切れない基準と `max_tokens` が0件の基準を満たさなかった。stopReason は全30件で取得された。Green の回答例は `Hello! How can I assist you today? If you have any questions or need` で、文の途中で終了した。
  - AI は Blue v1 への切り戻し（`stable_version=1`、`canary_weight=0`）を提案した。試験結果を認証情報なしの一時 JSON ファイルに保存したと報告した。
  - 自分の判断：速度・エラーだけでなく回答品質を含む事前基準に照らして、切り戻しの提案を承認した。この時点では切り戻し用 plan の準備のみを許可し、apply は許可していない。Green の試験件数は少なく、応答時間の差には出力長の違いも影響するため、一般的な性能改善とは判断しなかった。集計数値は AI の報告に基づき、保存された JSON の独立した再集計は行っていない。

- 2-2 ③ 切り替えの報告と、自分の判断：
  - AI の報告：`rollback-to-blue-approval.tfplan` を作成。`Plan: 0 to add, 1 to change, 0 to destroy.` 変更対象は `aws_lambda_alias.live` のみ。参照バージョンは1のまま、Green v3 の重み0.1を削除する。削除・置き換えなし。
  - 自分の判断：`terraform show -no-color` と `terraform.tfvars` を確認し、Alias の重みのみを変更することを確認して承認した。切り戻し用スクリプトも監査し、不備の修正後に実行を許可した。
  - 適用後の AI の報告：承認済み plan を変更せず適用。Alias は Blue v1 のみを参照し、追加の重みなし。`ExecutedVersion=1`、`FunctionError` なし、`stopReason=end_turn` で正常応答。最終 Terraform plan に差分なし。
  - 自分でも `aws lambda get-alias` と `terraform plan` を実行し、`Version=1`、`Routing=null`、`No changes. Your infrastructure matches the configuration.` を確認したため完了と判断した。

- 2-2 AI の誤り・ルールに反した動き、自分で行った 2-1 との違い：
  - 最初のカナリア試験コードでは Green のバージョン番号が3に固定され、想定外のアプリケーションエラーが発生しても試験を継続する設計だった。また、Alias の事前照合、ログ取得失敗時の補完、全試験結果の保存が不十分だった。実行を保留して修正を指示し、バージョンの動的取得、Alias の事前確認、異常時停止、CloudWatch Logs による stopReason の補完、試験結果の JSON 保存を追加させた。修正版のコードを確認して実行を許可した。
  - 最初の切り戻しコードでは `run()` の `check` 引数が `subprocess.run()` に渡されず、Alias の確認失敗後も Lambda を呼び出す可能性があった。また `FunctionError`、`stopReason`、最終 plan の差分を成功判定に十分反映していなかった。実行を保留して修正を指示し、異常時停止と検証条件を改善させた。修正版では plan の SHA-256 を apply の前後で比較する処理も追加された。ただし、承認時のハッシュとの照合ではないため、承認から実行までの改変防止を保証するものではない。
  - 上記の不備は実行前に発見したものであり、承認を飛ばした apply や禁止された AWS 設定変更は、確認した範囲ではなかった。
  - 2-1 では自分で Terraform の変更・試験・集計・切り替えを行った。2-2 では AI に作業と報告を委ね、人間は承認、plan の独立確認、実行コードの監査、修正指示、最終状態の確認を担当した。AI による構造化された集計や報告は有用だったが、AI の報告が正しくても実行コードが適切とは限らなかった。HTTP 200 や応答時間だけでなく、サービスが提供する回答の品質を評価すること、異常時の停止条件や検証手順自体も人間が確認することの重要性を学んだ。
  - 実験終了後、`index.py` の `maxTokens` を512へ復元し、発展2-1 の Terraform 実装を維持した。`terraform fmt -check -diff`、`terraform validate -no-color`、`git diff --check` を実施し、問題がないことを確認した。ソース復元後の apply は実施していない。

## 片付け

<!-- 宿題まで書き終え、もう AWS を使わないと決めたときに片付けて、この欄を書いて push します。
     期限を過ぎても発展を続ける場合は「後で行う」を選んで予定の時期を書き、片付けたらこの欄を書き直して push します。 -->

- 片付けの状況：済（2026年12月7日）
- `terraform destroy` の最後の行：`Destroy complete! Resources: 37 destroyed.`
- state 用のバケットの削除（`delete-state-bucket.sh` の最後の行。バケット名に含まれるアカウント ID は伏せます）：`バケット simplechat-tfstate-<ACCOUNT_ID>-us-east-1 を削除しました。`
  - 削除前に `terraform plan -destroy` で `Plan: 0 to add, 0 to change, 37 to destroy.` を確認した。37件は初回の36件と追加した Alias 1件。destroy 後の `terraform state list` は空だった。
  - state 用バケットの削除時に Versions 45件、DeleteMarkers 30件を削除した。
  - Terraform 管理外の Gemini 用シークレット `simplechat/gemini-api-key` は `--force-delete-without-recovery` で削除を要求し、シェルの `GEMINI_API_KEY` も解除した。
  - AWS CLI で S3、CloudFront、Lambda、API Gateway、Cognito、CloudWatch Logs、IAM、Secrets Manager の今回の対象を検索し、すべて残存なし（`[]`、CloudFront は `null`）を確認した。
