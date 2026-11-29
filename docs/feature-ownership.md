# Feature ownership

This is an architecture inventory for the ICED1089 Vitrine fork. Selected non-entitlement improvements can be ported from Eevee without loading its full runtime.

Open **Mod Settings → Mod → Feature ownership** to see the same inventory and the existing Eevee injection detector.

| Area | Implementation owner |
| --- | --- |
| Liquid Glass, appearance, player, mini-player, queue UI and tabs | Vitrine |
| Lyrics, karaoke, audio effects, gestures, haptics and Live Activities | Vitrine |
| Settings and diagnostics | Vitrine |
| Playback service and subscription entitlements | Spotify |
| Existing privacy and ad-related code | Vitrine, including upstream Eevee-derived code |
| Direct-share link cleaning | Eevee-inspired implementation in Vitrine's Privacy module |
| Separate Eevee runtime | Not bundled by the standard build |

## Boundaries

- Preserve Vitrine's UI and existing settings. The direct-sharing privacy port uses the existing Clean shared links switch; it does not change account state.
- Upstream reference: [Eevee CleanShareLinks](https://github.com/SideloadLabs/EeveeSpotifyReincarnated/blob/a59d63f43232d137d340bf0dbd540ff5f216dca0/Sources/EeveeSpotify/CleanShareLinks.x.swift). The port intentionally limits nested URL cleaning to recognized sharing schemes. The host harness has regression cases; device behavior still needs validation.
- The standard IPA build does not fetch or inject an independent Eevee binary.
- Eevee's full initialization overlaps Vitrine's player, lyrics, appearance, settings, and other features. Do not assume its default build is isolated.
- A separately injected Eevee tweak is reported by the existing detector; this is not a full runtime hook audit.
- Spotify remains the authority for subscription access. Do not treat visual changes as proof of entitlement.
- Review and test any future permitted upstream UI or privacy changes independently before pinning a compatible revision.

References: [Vitrine upstream](https://github.com/My-Name-Is-Jeff/vitrine), [Eevee upstream](https://github.com/SideloadLabs/EeveeSpotifyReincarnated).
