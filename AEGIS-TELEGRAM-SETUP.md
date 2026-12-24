# AEGIS Telegram report setup

This workflow sends a read-only aggregate report from the existing AEGIS Supabase project to the Telegram chat configured in GitHub Actions.

## Required repository Actions secrets

Add these four secrets under **Settings → Secrets and variables → Actions**:

- `AEGIS_SUPABASE_URL`: the existing AEGIS project URL.
- `AEGIS_SUPABASE_SERVICE_ROLE_KEY`: the project's service-role key. Store it only as an encrypted Actions secret; never commit or paste it into source files or chat.
- `TELEGRAM_TOKEN`: token for the existing Telegram bot, from BotFather.
- `TELEGRAM_CHAT_ID`: destination chat ID. It is intentionally not hard-coded in this repository.

The service-role key is highly privileged. This workflow's code uses it only for HTTP HEAD/GET requests and never writes to Supabase, but anyone able to modify this workflow on the default branch could change that code. Restrict repository write access and review workflow changes. A future hardening step should replace this key with a narrowly scoped read-only reporting endpoint/credential.

## Run

1. Add the four secrets.
2. Open **Actions → AEGIS Telegram Daily Report**.
3. Select branch `feature/aegis-daily-telegram-report` and choose **Run workflow**.
4. After confirming delivery, review and merge this branch into `main` to enable the daily 08:00 UTC schedule.

This workflow is separate from the legacy price bot. It does not call an exchange API, place orders, change AEGIS settings, start the paused chain poller, run strategies, or access the sealed research Test set.

## Report semantics

The report counts existing transfer observations, missing USD/direction/DEX fields, wallet swap evidence, Hunter signals, and registry coverage labels. It does not label wallets as profitable and does not infer buy/sell activity from native transfers.
