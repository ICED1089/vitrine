#!/usr/bin/env python3
"""Prepare pinned Eevee for the experimental Vitrine ownership profile."""
import pathlib
import re
import subprocess
import sys

PIN = "f0b296b67d7de418409a680cee4f003d1a167720"
root = pathlib.Path(sys.argv[1]).resolve()
actual = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
if actual != PIN:
    raise SystemExit(f"Unexpected Eevee revision: {actual}")
src = root / "Sources/EeveeSpotify"
entry = src / "Tweak.x.swift"
text = entry.read_text()

def once(old, new=""):
    global text
    if text.count(old) != 1:
        raise SystemExit("Unexpected Eevee startup layout: " + old[:80])
    text = text.replace(old, new, 1)

# The profile changes module activation, not upstream account/ad implementations.
for call in (
    "activateTheme()", "activateLiquidGlass()", "activatePlayerGestures()",
    "activatePlayerHaptics()", "activateHomeDeclutter()", "activateGlassCustomTabs()",
    "activateHomeGradient()", "activateArtistHides()", "activatePlaylistHides()",
    "HideJam.activate()", "activateRemoteFlags()", "activateRatingPromptBlock()",
    "activateEeveeCrossfadeForce()", "activateCarPlayCrashFix()",
    "activatePixieAuthenticationCapture()",
):
    once("        " + call + "\n")

once("""        if UserDefaults.patchType.isPatching,
           NSClassFromString(LocalPlaylistDownloadHeaderHook.targetName) != nil {
            LocalPlaylistDownloadGroup().activate()
        }
""")
# 9.2.2 follows the upstream 9.1+ hook target. Do not activate duplicate
# settings, lyrics, karaoke, shuffle, probes, or SponsorBlock modules.
marker = "            let lyricsEnabled = UserDefaults.lyricsSource.isReplacingLyrics"
if text.count(marker) != 1:
    raise SystemExit("Unexpected Eevee lyrics startup layout")
text = text[:text.index(marker)] + """            eeveeBreadcrumb("Vitrine ownership profile: selected upstream modules")
        }
    }
}
"""
once("struct PremiumBootstrapGroup: HookGroup { }",
     """// Runtime marker: Vitrine must distinguish this restricted profile from a full Eevee.
@objc(VitrineEeveeOwnershipProfile)
final class VitrineEeveeOwnershipProfile: NSObject { }
struct VitrineInactiveGroup: HookGroup { }
struct PremiumBootstrapGroup: HookGroup { }""")
once('        eeveeBreadcrumb("Tweak init() entered")',
     '        eeveeBreadcrumb("Tweak init() entered")\n        UserDefaults.lyricsSource = .notReplaced\n        eeveeBreadcrumb("Vitrine owns lyrics; Eevee lyrics disabled")')
entry.write_text(text)

# A saved preference from a previous standalone Eevee build must never re-enable its lyrics.
lyrics_prefs = src / "Lyrics/Models/Settings/LyricsSource+UserDefaults.swift"
body = lyrics_prefs.read_text()
old = """        get {
            if let rawValue = container.object(forKey: lyricsSourceKey) as? Int {
                return LyricsSource(rawValue: rawValue) ?? .defaultSource
            }

            return LyricsSource.defaultSource
        }
        set (newSource) {
            container.set(newSource.rawValue, forKey: lyricsSourceKey)
        }"""
if body.count(old) != 1:
    raise SystemExit("Unexpected Eevee lyrics preference layout")
lyrics_prefs.write_text(body.replace(old, """        get { .notReplaced }
        set { container.set(LyricsSource.notReplaced.rawValue, forKey: lyricsSourceKey) }"""))

# Explicitly allow only the reviewed account/ad/privacy source files.
# Non-owned Orion hooks, including DefaultGroup hooks that would otherwise
# run before Tweak.init(), belong to a group which is never activated.
owned = {
    "CleanShareLinks.x.swift",
    "Privacy/TelemetryBlock.x.swift",
    "ClientMessagingPlatformBlocker.x.swift",
    "DataLoaderServiceHooks.x.swift",
    "HttpClientURLSessionHooks.x.swift",
    "EeveeAdBlockerExtended.x.swift",
    "EeveePremiumForce.x.swift",
    "Premium/DynamicPremium+ModifyBootstrap.x.swift",
    "Premium/HubsAdBlocker.x.swift",
    "Premium/LikedSongsEnabler.x.swift",
    "Premium/ServerSidedReminder.x.swift",
    "Premium/TrackRowsEnabler.x.swift",
    "SessionProtection.x.swift",
    "UpsellPopupBlocker.x.swift",
    "UpsellServiceBlocker.x.swift",
}
for path in owned:
    if not (src / path).is_file():
        raise SystemExit("Missing reviewed source: " + path)

hook = re.compile(r"(?m)^[ \t]*(?:(?:final|private|internal|public|open|fileprivate)\s+)*(?:class|struct)\s+\w+[^\n{]*:\s*[^\n{]*\b(?:ClassHook|FunctionHook)\b[^\n{]*\{")
group = re.compile(r"(?m)^([ \t]*typealias Group\s*=\s*)[A-Za-z_][A-Za-z_0-9.]*")
disabled = []
for path in sorted(src.rglob("*.x.swift")):
    rel = path.relative_to(src).as_posix()
    if rel in owned or rel == "Tweak.x.swift":
        continue
    body = path.read_text()
    matches = list(hook.finditer(body))
    candidates = [line for line in body.splitlines()
                  if re.search(r"^\s*(?:(?:final|private|internal|public|open|fileprivate)\s+)*(?:class|struct)\s+.*(?:ClassHook|FunctionHook)", line)]
    if len(candidates) != len(matches):
        raise SystemExit("Unrecognized hook declaration in " + rel)
    if not matches:
        if group.search(body):
            raise SystemExit("Unrecognized hook grouping in " + rel)
        continue
    chunks = [body[:matches[0].start()]]
    for i, match in enumerate(matches):
        end = matches[i+1].start() if i+1 < len(matches) else len(body)
        section = body[match.start():end]
        found = list(group.finditer(section))
        if len(found) > 1:
            raise SystemExit("Ambiguous group declarations in " + rel)
        if found:
            section = group.sub(r"\g<1>VitrineInactiveGroup", section, count=1)
        else:
            offset = match.end() - match.start()
            section = section[:offset] + "\n    typealias Group = VitrineInactiveGroup\n" + section[offset:]
        chunks.append(section)
    path.write_text("".join(chunks))
    disabled.append((rel, len(matches)))

# Vitrine's privacy UI controls the selected Eevee implementations.
privacy = src / "Privacy/TelemetryBlock.x.swift"
body = privacy.read_text()
old = 'get { container.bool(forKey: "eeveeBlockTelemetry") }'
new = 'get { container.object(forKey: "spotifyglass.blockTelemetry") as? Bool ?? !container.bool(forKey: "spotifyglass.stock") }'
if body.count(old) != 1:
    raise SystemExit("Unexpected telemetry preference")
privacy.write_text(body.replace(old, new).replace('container.set(newValue, forKey: "eeveeBlockTelemetry")', 'container.set(newValue, forKey: "spotifyglass.blockTelemetry")'))
prefs = src / "Shared/Models/Extensions/UserDefaults+Extension.swift"
body = prefs.read_text()
old = 'container.object(forKey: cleanShareLinksKey) as? Bool ?? false'
new = 'container.object(forKey: "spotifyglass.cleanSharedLinks") as? Bool ?? !container.bool(forKey: "spotifyglass.stock")'
if body.count(old) != 1:
    raise SystemExit("Unexpected link-cleaning preference")
body = body.replace(old, new).replace('container.set(newValue, forKey: cleanShareLinksKey)', 'container.set(newValue, forKey: "spotifyglass.cleanSharedLinks")')
old_debug = 'private static let debugLoggingEnabledKey = "debugLoggingEnabled"'
if body.count(old_debug) != 1:
    raise SystemExit("Unexpected Eevee debug preference")
prefs.write_text(body.replace(old_debug, 'private static let debugLoggingEnabledKey = "spotifyglass.eevee.debugLogging"'))
if "VitrineInactiveGroup().activate()" in "\n".join(p.read_text() for p in src.rglob("*.x.swift")):
    raise SystemExit("Inactive group must never be activated")
if len(disabled) < 20:
    raise SystemExit("Unexpectedly few disabled hook files")
for path, count in disabled:
    print(f"Vitrine owns {path}: {count} Eevee hooks disabled")
print("Prepared pinned experimental profile; compilation and device verification required.")
