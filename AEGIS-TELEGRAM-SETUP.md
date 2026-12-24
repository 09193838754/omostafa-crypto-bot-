# AEGIS Telegram report setup

The workflow sends an aggregate, read-only AEGIS report through a dedicated authenticated reporting endpoint. It does **not** connect to Supabase directly from GitHub Actions.

## Required repository Actions secrets

Add these under **Settings → Secrets and variables → Actions** only after the dedicated endpoint has been deployed and its token configured:

- `AEGIS_REPORT_URL`: URL of the dedicated AEGIS reporting Edge Function.
- `AEGIS_REPORT_TOKEN`: a long random token accepted only by that reporting function.
- `TELEGRAM_TOKEN`: token for the existing Telegram bot, from BotFather.
- `TELEGRAM_CHAT_ID`: destination chat ID.

Do not add a Supabase `service_role` key to this repository. It is highly privileged and must remain inside Supabase's server-side environment. The reporting endpoint must authenticate the bearer token, perform only fixed read-only queries, return a compact JSON object with a `text` field, and never accept arbitrary table names or SQL from the caller.

## Current activation status

The GitHub reporter expects the endpoint contract `GET /` with `Authorization: Bearer <AEGIS_REPORT_TOKEN>` and JSON response `{"text":"..."}`. The endpoint still needs to be added to the AEGIS project, configured with a dedicated token, deployed, and verified before these Actions secrets are added. Until then, this workflow is intentionally not ready to send.

## Run after endpoint verification

1. Configure the endpoint and its server-side token in Supabase.
2. Add the four Actions secrets listed above.
3. Open **Actions → AEGIS Telegram Daily Report**.
4. Select branch `feature/aegis-daily-telegram-report` and choose **Run workflow**.
5. Confirm the report arrives before merging the branch into `main`.

## Report semantics

The report counts existing transfer observations, missing USD/direction/DEX fields, wallet swap evidence, Hunter signals, and registry coverage labels. It does not label wallets as profitable and does not infer buy/sell activity from native transfers.

The reporter is read-only. It does not place orders, change AEGIS settings, start the paused chain poller, run strategies, or access the sealed research Test set.
