# Grabby for Google Play

Adding a new certificate will **not** clear a Play Protect / "harmful app" warning. Android apps are always signed; the warning is about behavior. Grabby v5.9 is already signed with the same certificate used by the released APK:

- Certificate: `CN=Grabby, O=Grabby`
- SHA-256 fingerprint: `1e96 9691 728d 3b35 6dc6 6aef 6b88 bdb4 1075 c57c edeb 9a0c 4b86 b622 3e29 f7e`

Do not replace this key. Replacing it can break updates for existing installs and can make Play treat the upload as a different app unless Play App Signing is already managing the app signing key.

## What the Play build changes

Build with `-Pgrabby.playBuild=true`. The CI workflow `.github/workflows/play-store.yml` does this and uploads `Grabby-Play.aab` plus an optional `Grabby-Play.apk` as an Actions artifact. It does **not** publish a GitHub release.

In the Play build:

- GitHub/sideload APK updates are disabled in the web UI and backend.
- The native downloader refuses APK files; updates must come from Google Play.
- External links to APK/download URLs are blocked.
- The self-updating `yt-dlp` engine is disabled; only code bundled in the app version is used.
- `yt-dlp` is told not to fetch extra JavaScript components at runtime.
- The engine-update card and update banners are hidden.
- The existing signing keystore (`GRABBY_KEYSTORE` / `GRABBY_KS_PASS`) is still used, so the app identity does not change.

The normal GitHub release build is unchanged: `-Pgrabby.playBuild` defaults to `false`, so it keeps self-update support.

## Upload steps

1. Run the **Build Grabby for Play Store** workflow in `grabbyapp/grabby` (Actions → Run workflow), or push a `play-5.9` tag.
2. Download the `Grabby-Play-5.9` artifact.
3. In Play Console, upload `Grabby-Play.aab`. If the existing app cannot use bundles, upload `Grabby-Play.apk` instead.
4. If Play prompts about App Signing, enrol carefully and keep the existing app signing key. Do not create a new app signing key for an existing app.
5. Complete Data safety, Privacy policy, Permissions declaration, and store listing. Be explicit that Grabby downloads public videos/media at the user's request and shows ads.
6. Submit for review. If Play still reports a policy or malware issue, the exact wording matters; a certificate change is not the fix.

## Why this helps

Google Play policy prohibits apps from self-updating or downloading executable code from outside Google Play. Grabby's GitHub build downloads a newer APK and a newer `yt-dlp` wheel at runtime; that is useful for a sideloaded app but is a policy problem for Play. The Play build removes those paths.
