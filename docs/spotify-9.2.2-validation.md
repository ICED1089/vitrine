# Spotify 9.2.2 validation

Status: **unverified in this fork**, as of 2026-11-29. Keep 9.1.78, 9.1.88 and 9.1.90 in the supported list until actual runtime evidence warrants a change.

## Evidence

- Spotify 9.2.2 was released on 2026-11-20: https://apps.apple.com/in/app/spotify-music-and-podcasts/id324684580
- Upstream Vitrine beta 17 documents 9.1.78, 9.1.88 and 9.1.90 as tested: https://github.com/My-Name-Is-Jeff/vitrine
- Retrine, a substantially diverged Vitrine fork, lists 9.2.2 as supported: https://github.com/oneulddu/Retrine . Its result does not establish compatibility for this fork.
- The existing pipeline reads the actual input version and regenerates its feature flag table. No version allowlist change is necessary to attempt a build.

## Validation gate

1. Build from a clean, authorized 9.2.2 input using the existing IPA workflow and retain the artifact privately. Do not commit the input binary.
2. Compare the Objective-C class, method and ivar metadata against 9.1.90 and the hooks and calls in tweak/Sources. Investigate missing symbols and signature changes; do not blindly disable guards.
3. Verify the output version, app plist overrides, Live Activity extension and app group shim.
4. On an iPhone, test cold launch, relaunch, account login, both appearance modes, Home, Search, Library, albums, playlists, artist pages, custom tabs and navigation.
5. Test ordinary playback, pause, seek, queue, lyrics, lock screen controls, background playback, Spotify Connect, and Live Activities with a supported signing method. Record any LiveContainer-specific limitations separately. AI DJ should be tested only on an account eligible for it.
6. Fix reproducible regressions with narrow changes and repeat the relevant checks on 9.1.90. Preserve older-version fallbacks.
7. Only after successful device testing, change the version classification in `tweak/Sources/App/Onboarding/Onboarding.h` and update the README consistently. Do not mark a build supported on compilation alone.

No 9.2.2 binary or device-test results were available when this note was written.

## Initial compatibility port

Selected UI compatibility changes adapted from GPL-3.0 Retrine commits [407e067](https://github.com/oneulddu/Retrine/commit/407e0677db1beeea76fa5d6d681dc502cc353c10), [6933b2e](https://github.com/oneulddu/Retrine/commit/6933b2e5fe61ffee1480baf8464df0fa539f5de5), [69c9d33](https://github.com/oneulddu/Retrine/commit/69c9d33f257da5eebc528e9f9e4c6dec1962d3f9) and [a5dd8ab](https://github.com/oneulddu/Retrine/commit/a5dd8ab16307f97e648993acbc9e043cbe8625b0). The credits-card marker, conditional collection hooks, nested Library header lookup, and Swift private-view lookup for the drawer, mini-player and artwork are included. The divergent compact-library and unrelated modules are not imported. The private-view fallback scans the main image; LiveContainer behavior needs separate verification. Retrine's [d7d70e2](https://github.com/oneulddu/Retrine/commit/d7d70e25a10e6020e21b2f552556dd803c700398) reports one missing sing-along lyrics-source tap hook; it has not been identified in this fork. This port does not certify 9.2.2 or change the supported-version list.

## Update: 2026-12-04

The November 29 combined beta.17 build on Spotify 9.2.2 succeeded: https://github.com/ICED1089/vitrine/actions/runs/46296478940 . Packaging checks confirmed Vitrine, Eevee, metadata and the original app extensions. Device runtime remains unverified. Upstream beta.18 now lists 9.2.2 and 9.2.4 as likely to work; retain its distinction between likely and supported. Spotify 9.2.6 is a newer unverified candidate. Validate beta.18 against 9.2.2 first, then assess newer input builds separately. Do not treat a completed IPA build as a passing device test.
