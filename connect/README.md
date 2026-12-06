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

## Protected standalone setup (Render)

The Node server is an alternative to the original Vercel handlers. Deploy only for temporary account connection and private upload testing. The GitHub Actions publisher runs independently; stop the temporary web service when connections and tests are complete. Do not deploy the original unprotected serverless endpoints directly to a public host. Render blueprint: `connect/render.yaml` (select this Blueprint Path in Render). The free plan has quotas and may sleep; do not upgrade or add paid services without explicit owner approval.

The server requires HTTPS in deployment, HTTP Basic username `admin` and the generated `CONNECT_ADMIN_PASSWORD` from the hosting dashboard (at least 10 characters; use a unique, randomly generated password, preferably longer). Enter that password in the browser's native authentication dialog, never in chat or GitHub. `PUBLIC_BASE_URL` defaults to Render's supplied HTTPS URL. Register the exact callback URLs with Google/Meta. Set the other required environment variables directly in the hosting dashboard; never put values in commits. Use a GitHub App scoped solely to this repository with minimum permissions. Google OAuth testing-mode refresh tokens may expire; verify app publishing/audit requirements before enabling public upload. The Box Pop Quiz Facebook login flow is not implemented by the Instagram Login connector; do not use its token until login mode and API identity are confirmed. The account list reports only whether secret names exist, not whether tokens remain valid.

Local no-credential smoke test: `node --test server.test.js`. No publishing is performed by these tests.
