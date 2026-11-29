# Feature ownership

Experimental combined profile for Spotify 9.2.2, based on Vitrine beta.17 and Eevee 7.5.0 (pinned source commit `f0b296b67d7de418409a680cee4f003d1a167720`).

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
