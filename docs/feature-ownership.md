# Feature ownership

This is a read-only architecture inventory for the ICED1089 Vitrine fork, not a new tweak integration.

Open **Mod Settings → Mod → Feature ownership** to see the same inventory and the existing Eevee injection detector.

| Area | Implementation owner |
| --- | --- |
| Liquid Glass, appearance, player, mini-player, queue UI and tabs | Vitrine |
| Lyrics, karaoke, audio effects, gestures, haptics and Live Activities | Vitrine |
| Settings and diagnostics | Vitrine |
| Playback service and subscription entitlements | Spotify |
| Existing privacy and ad-related code | Vitrine, including upstream Eevee-derived code |
| Separate Eevee runtime | Not bundled by the standard build |

## Boundaries

- Preserve Vitrine's UI, existing settings and existing code. This documentation does not change runtime hooks or account state.
- The standard IPA build does not fetch or inject an independent Eevee binary.
- Eevee's full initialization overlaps Vitrine's player, lyrics, appearance, settings, and other features. Do not assume its default build is isolated.
- A separately injected Eevee tweak is reported by the existing detector; this is not a full runtime hook audit.
- Spotify remains the authority for subscription access. Do not treat visual changes as proof of entitlement.
- Review and test any future permitted upstream UI or privacy changes independently before pinning a compatible revision.

References: [Vitrine upstream](https://github.com/My-Name-Is-Jeff/vitrine), [Eevee upstream](https://github.com/SideloadLabs/EeveeSpotifyReincarnated).
