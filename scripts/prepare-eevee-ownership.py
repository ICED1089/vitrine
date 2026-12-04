#!/usr/bin/env python3
"""Prepare pinned Eevee for the experimental Vitrine ownership profile."""
import pathlib
import re
import subprocess
import sys

PIN = "85d61ac2efffbdc5e0c5298e692fca74ef797f63"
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
    "activatePixieAuthenticationCapture()", "activateSpeedPitch()",
    "NativeOfflineLyrics.shared.start()", "EeveeOfflineLyricsDownloader.shared.start()",
    "activateNebulaAttributes()",
):
    once("        " + call + "\n")

once("""        if UserDefaults.patchType.isPatching,
           NSClassFromString(LocalPlaylistDownloadHeaderHook.targetName) != nil {
            LocalPlaylistDownloadGroup().activate()
        }
""")
# Keep the new offline-lyrics logging and experiment startup inactive as well.
once("        _ = pixieStartupLog\n")
once("""        if UserDefaults.experimentsOptions.showInstagramDestination {
            RemoteFlags.shared.force(InstagramShareFlags.all, by: "Instagram")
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

# Vitrine owns audio effects. In addition to suppressing startup, disable the
# native installer so an accidental call cannot install Eevee audio hooks.
audio = root / "Sources/EeveeSpotifyC/SpeedPitch/EeveeSpeedPitch.m"
body = audio.read_text()
start = "BOOL EeveeSpeedPitchInstall(BOOL pitchFollowsSpeed, void (^log)(NSString *message)) {"
end = "\nBOOL EeveeSpeedPitchSpeedAvailable(void) {"
if body.count(start) != 1 or body.count(end) != 1:
    raise SystemExit("Unexpected Eevee native audio installer")
i, j = body.index(start), body.index(end)
if i >= j:
    raise SystemExit("Unexpected native audio installer order")
audio.write_text(body[:i] + start + "\n    return NO; // Vitrine is the sole audio engine owner.\n}\n" + body[j:])

# Disable the Swift activation entry points, including the equalizer observer.
# The implementation remains available at link time, but no audio hooks or route
# observers should be started from the restricted profile.
for name in ("SpeedPitch", "Equalizer"):
    path = src / "Player" / (name + ".swift")
    body = path.read_text()
    start = "    static func activate() {\n"
    end = "\n    }\n}"
    if body.count(start) != 1:
        raise SystemExit("Unexpected Eevee audio activation: " + name)
    i = body.index(start)
    j = body.find(end, i)
    if j < 0:
        raise SystemExit("Unexpected Eevee audio activation end: " + name)
    path.write_text(body[:i] + start + "        // Vitrine owns audio effects.\n" + body[j:])

# The new native audio sources must not install hooks automatically. The clock
# hooks are named groups; only explicit installation would activate them.
native = root / "Sources/EeveeSpotifyC"
for directory in ("SpeedPitch", "Equalizer"):
    for path in sorted((native / directory).rglob("*")):
        if path.suffix not in {".m", ".mm", ".x", ".xm", ".c", ".cpp"}:
            continue
        body = path.read_text()
        if re.search(r"%ctor\b|__attribute__\s*\(\(\s*constructor\b|(?m:^\s*\+\s*\(void\)\s*load\b)", body):
            raise SystemExit("Unexpected automatic native audio initializer: " + str(path))
print("Vitrine owns audio: Eevee speed, pitch, EQ and audio clock activation disabled.")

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
old = 'get { container.object(forKey: "eeveeBlockTelemetry") as? Bool ?? true }'
new = 'get { container.object(forKey: "spotifyglass.blockTelemetry") as? Bool ?? !container.bool(forKey: "spotifyglass.stock") }'
if body.count(old) != 1:
    raise SystemExit("Unexpected telemetry preference")
privacy.write_text(body.replace(old, new).replace('container.set(newValue, forKey: "eeveeBlockTelemetry")', 'container.set(newValue, forKey: "spotifyglass.blockTelemetry")'))
prefs = src / "Shared/Models/Extensions/UserDefaults+Extension.swift"
body = prefs.read_text()
old = 'container.object(forKey: cleanShareLinksKey) as? Bool ?? true'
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
