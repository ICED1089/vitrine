# Feature ownership

Experimental combined profile: Vitrine 1.0.0-beta.22 (upstream main synced 2026-12-14) and Eevee 7.5.1 (pinned source commit `85d61ac2efffbdc5e0c5298e692fca74ef797f63`).

| Area | Combined profile owner |
| --- | --- |
| Existing account-related and ad modules | Eevee |
| Telemetry and shared-link cleaning | Eevee |
| Appearance, player, navigation, tabs, artwork | Vitrine |
| Lyrics, karaoke, effects, AutoMix, gestures, haptics, Live Activity | Vitrine |
| Feature flags, diagnostics, settings, podcast SponsorBlock | Vitrine |
| Subscription entitlements and playback service | Spotify |

The combined profile is the default workflow option; turn it off for standalone Vitrine. The workflow builds Eevee from a pinned checkout, suppresses overlapping startup calls and routes non-owned Orion hooks to an inactive group. Vitrine's duplicate account/ad/privacy modules are inactive at runtime; privacy controls use Vitrine's existing preferences. No new entitlement or download bypass code is introduced.

## Validation gate

- Build with the user's decrypted Spotify 9.2.2 IPA.
- Verify both dylibs, dependencies, metadata and all app extensions.
- On a test device verify launch, sign-in, normal account entitlements, playback, settings, lyrics, artwork, tabs, AutoMix and Live Activity.
- Review runtime hook logs and verify that non-owned modules never install hooks. A source filter is not proof of complete runtime isolation.
- Check privacy controls, reset behavior and legitimate account access.
- Do not treat a successful package build as device verification. No claim of 9.2.2 compatibility or a successful build is made here.

## Lyrics ownership and Eevee settings

The restricted Eevee binary carries an Objective-C runtime marker, forces its lyrics source to `notReplaced`, and does not activate its lyrics hook groups. Vitrine recognizes that profile without relying on the old saved Eevee lyrics preference. An unrecognized independent Eevee keeps the usual conflict safeguard. The combined build offers **Mod Settings → Eevee Settings**, a restricted page for privacy and debug logging using the existing Vitrine preference store. UI, lyrics and other non-owned Eevee controls are deliberately omitted. Test existing-install migration and word-timed lyrics on Spotify 9.2.2 before declaring the fix verified.

## Beta.18 integration (2026-12-04)

All 36 upstream commits were merged while retaining the existing ownership profile and build caches. The November 29 beta.17 combined build on Spotify 9.2.2 succeeded (Actions run 46296478940); device validation is still not recorded. Beta.18 classifies 9.2.2 and 9.2.4 as likely to work, not fully supported. Neither beta.18 nor Spotify 9.2.6 has been verified in this fork.

Eevee 7.5.1 was released December 1 and supports Spotify 9.2.0 and 9.2.2. The restricted profile keeps Vitrine as the sole owner of speed, pitch, equalizer, audio clock, lyrics, karaoke, appearance and flags. The updated preparation script suppresses the new audio and offline-lyrics startup calls, disables the audio activation entry points and native installer, checks native audio sources for automatic initialization, and continues to isolate non-owned Swift hooks. The build skips Eevee's unused karaoke shader. No new entitlement or download module is activated by this integration; existing upstream account/ad modules may have changed in this release and their behavior is not certified. Spotify remains responsible for access. Compilation and device testing are still required. The previous 7.5.0 beta.18 integration remains recoverable at commit `fa372ece7f1b4bf2b8bcda12b78c05cdc5915b0e`.

## Upstream sync (2026-12-14)

The fork's `main` now includes upstream Vitrine 1.0.0-beta.19 through beta.22 and subsequent upstream commits through 2026-12-14. The restricted Eevee 7.5.1 ownership profile, preparation script and local build integration were retained during the merge.

Upstream identifies Spotify 9.2.4 as its primary target and 9.2.6 as likely to work. Those labels do not certify the combined Eevee profile in this fork. GitHub source checks passed after the sync, but no full post-sync IPA build or device runtime validation is recorded. Build against the exact Spotify IPA and complete device checks before claiming compatibility.
