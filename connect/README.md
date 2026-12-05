# Account connection screen

This Vercel app connects a channel to YouTube or Instagram, verifies the returned platform identity against `channels.yml`, then writes the resulting refresh/access token to the repository's encrypted GitHub Actions Secrets. It never logs or returns token values.

## Deployment configuration

Set the Vercel project root to `connect/`, then configure these environment variables before using the screen:

- `PUBLIC_BASE_URL`: the deployed HTTPS origin, without a trailing slash.
- `REPO_REF`: `claude/kreekcraft-gta6-clips-s43raw`.
- `STATE_HMAC_KEY`: random high-entropy secret used to validate OAuth state.
- `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`: Google Web OAuth client; register `PUBLIC_BASE_URL/api/google/callback` as an authorized redirect URI and enable YouTube Data API v3.
- `META_APP_ID`, `META_APP_SECRET`: Meta app with Instagram API with Instagram Login; register `PUBLIC_BASE_URL/api/instagram/callback`.
- `GITHUB_APP_ID`, `GITHUB_APP_INSTALLATION_ID`, `GITHUB_APP_PRIVATE_KEY`: GitHub App installed only on `dogukanozturk3333-jpg/kreekcraft-clips` with repository **Secrets: write** permission.

Google requests `youtube.upload` and `youtube.readonly` with offline access. Instagram requests `instagram_business_basic` and `instagram_business_content_publish`. The current account mapping is read from the branch's `channels.yml`; no passwords or access tokens belong in source control.

The screen only connects and verifies accounts. It does not enable channel publishing or publish an Instagram Reel.
