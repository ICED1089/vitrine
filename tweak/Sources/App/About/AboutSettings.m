#import "Core/SGCore.h"
#import "Settings/SGPageStyle.h"
#import "About.h"
#import "App/Onboarding/Onboarding.h"
#import "Shared/AutoMix/AutoMix.h"
#import "Shared/Lossless/LosslessQuality.h"
#import "Shared/LyricsSources/LyricsSources.h"
#import "Shared/Lyrics/Lyrics.h"
#import "Shared/LyricsTranslation/LyricsTranslation.h"

// Every key of the mod's is under one prefix, so a reset is a sweep of the defaults with the stock
// marker of SGPrefs.h left behind; the hooks read them at launch, so it ends in a restart.
static void resetAll(void) {
    // Spotify's own settings that AutoMix and Lossless changed go back first, while the keys that hold them are there.
    SGAutoMixApply(NO);
    SGLosslessLowerQuality(NO);
    NSUserDefaults *store = NSUserDefaults.standardUserDefaults;
    NSUInteger removed = 0;
    for (NSString *key in [store persistentDomainForName:NSBundle.mainBundle.bundleIdentifier].allKeys) {
        if (![key hasPrefix:@"spotifyglass."]) continue;
        [store removeObjectForKey:key];
        removed++;
    }
    [store setBool:YES forKey:SGKeyStock];
    SGLog(@"reset: removed %lu keys", (unsigned long)removed);
    SGRestartSpotify();
}

static void confirmReset(void) {
    UIAlertController *alert = [UIAlertController alertControllerWithTitle:SGL(@"Reset all settings?")
                                                                  message:SGL(@"Every switch goes off, flag overrides and the tab bar layout are cleared, and Spotify restarts as it came, with the mod doing nothing until asked. If Eevee is bundled, its own account and ad modules are not reset by this action. Spotify's own settings are untouched.")
                                                           preferredStyle:UIAlertControllerStyleAlert];
    [alert addAction:[UIAlertAction actionWithTitle:SGL(@"Reset and restart") style:UIAlertActionStyleDestructive handler:^(UIAlertAction *action) { resetAll(); }]];
    [alert addAction:[UIAlertAction actionWithTitle:SGL(@"Cancel") style:UIAlertActionStyleCancel handler:nil]];
    [SGTopController() presentViewController:alert animated:YES completion:nil];
}

// Reset all leaves the Keychain alone, so a key outlives a reset; this takes every item Vitrine keeps there.
static void confirmClearKeychain(void) {
    UIAlertController *alert = [UIAlertController alertControllerWithTitle:SGL(@"Clear Keychain?")
                                                                  message:SGL(@"The Gemini, OpenAI-compatible and Anthropic API keys, the OpenAI-compatible server and the Spicy Lyrics key are removed from this iPhone. Settings stay as they are.")
                                                           preferredStyle:UIAlertControllerStyleAlert];
    [alert addAction:[UIAlertAction actionWithTitle:SGL(@"Clear Keychain") style:UIAlertActionStyleDestructive handler:^(UIAlertAction *action) {
        SGAIForgetKeys();
        SGSpicyLyricsForgetKey();
        SGLog(@"reset: keychain cleared");
    }]];
    [alert addAction:[UIAlertAction actionWithTitle:SGL(@"Cancel") style:UIAlertActionStyleCancel handler:nil]];
    [SGTopController() presentViewController:alert animated:YES completion:nil];
}

static SGModRow *withSymbol(SGModRow *row, NSString *symbol) {
    row.symbol = symbol;
    return row;
}

// A read-only inventory; it does not enable modules, modify account state, or change playback.
static UIViewController *featureOwnershipPage(void) {
    return [[SGModPage alloc] initWithTitle:@"Feature ownership"
        intro:@"Which component supplies each feature in this fork. This page is informational; it does not change any settings."
        sections:@[
            SGSection(@"Interface and local features", @[
                SGStatRow(@"Liquid Glass and appearance", ^NSString *{ return @"Vitrine"; }),
                SGStatRow(@"Player, queue UI and tabs", ^NSString *{ return @"Vitrine"; }),
                SGStatRow(@"Lyrics and karaoke", ^NSString *{ return @"Vitrine"; }),
                SGStatRow(@"Audio effects and gestures", ^NSString *{ return @"Vitrine"; }),
                SGStatRow(@"Haptics and Live Activities", ^NSString *{ return @"Vitrine"; }),
                SGStatRow(@"Mod Settings", ^NSString *{ return @"Vitrine"; }),
            ]),
            SGNotedSection(@"Playback and account", @[
                SGStatRow(@"Subscription entitlements", ^NSString *{ return @"Spotify"; }),
                SGStatRow(@"Playback service", ^NSString *{ return @"Spotify"; }),
                SGStatRow(@"Ads and privacy modules", ^NSString *{
#if SG_EEVEE_OWNERSHIP
                    return @"Eevee (experimental)";
#else
                    return @"Vitrine";
#endif
                }),
                SGStatRow(@"Direct-share link cleaning", ^NSString *{
#if SG_EEVEE_OWNERSHIP
                    return @"Eevee";
#else
                    return @"Vitrine, Eevee-derived";
#endif
                }),
            ], @"Vitrine contains existing Eevee-derived code. In the experimental combined profile, Eevee owns the account, ads and privacy modules; Vitrine owns other features. Spotify determines access to paid services."),
            SGNotedSection(@"Runtime detection", @[
                SGStatRow(@"Separate Eevee tweak", ^NSString *{ return SGEeveeSpotifyInjected() ? @"Detected" : @"Not detected"; }),
                SGLinkRow(@"Ownership documentation", nil, @"https://github.com/ICED1089/vitrine/blob/main/docs/feature-ownership.md"),
            ], @"A second full tweak can conflict with Vitrine. Detection does not establish which hooks are active or whether a feature works."),
        ] footer:nil];
}

// Which build this is, whether GitHub has a newer release, and where to reach the mod: without these
// rows a build that is already installed has no way of telling its user that anything moved on.
UIViewController *SGAboutPage(void) {
    SGModRow *reset = withSymbol(SGActionRow(@"Reset all settings", nil, ^{ confirmReset(); }), @"trash");
    reset.color = SGRed();
    SGModRow *clearKeys = withSymbol(SGActionRow(@"Clear Keychain", nil, ^{ confirmClearKeychain(); }), @"key");
    clearKeys.color = SGRed();
    NSString *spotify = SGSpotifyVersion();
    if ([SGSpotifyLikelyWorksVersions containsObject:spotify]) spotify = [NSString stringWithFormat:SGL(@"%@, likely works"), spotify];
    else if (![SGSpotifySupportedVersions containsObject:spotify]) spotify = [NSString stringWithFormat:SGL(@"%@, made for %@"), spotify, SGSpotifyMadeFor];
    SGModRow *updates = SGPageRow(@"Updates", ^UIViewController *{ return SGUpdatePage(); });
    updates.value = ^NSString *{ return SGUpdateStatus(); };
    // A release build can opt into betas; a beta build starts opted in. Either way a check follows at
    // once, since the stored list only holds what counted at the last one.
    SGModRow *betas = SGSwitchRow(@"Include betas", @"Offer test builds ahead of each release", SGKeyUpdateBetas);
    betas.defaultOn = SGBuildIsBeta();
    betas.changed = ^(BOOL on) { SGCheckForUpdate(YES); };
    NSMutableArray<SGModRow *> *links = [NSMutableArray array];
    if (SGRepoURL) [links addObject:withSymbol(SGLinkRow(@"GitHub", nil, SGRepoURL), @"chevron.left.forwardslash.chevron.right")];
    [links addObjectsFromArray:@[
        withSymbol(SGPageRow(@"Feature ownership", ^UIViewController *{ return featureOwnershipPage(); }), @"square.stack.3d.up"),
        withSymbol(SGPageRow(@"Licenses", ^UIViewController *{ return SGLicensesPage(); }), @"doc.text"),
        withSymbol(SGActionRow(@"Welcome tour", nil, ^{ SGShowOnboarding(); }), @"map"),
    ]];
    if (SGWhatsNewChanges().count) [links insertObject:withSymbol(SGActionRow(@"What's New", nil, ^{ SGShowWhatsNew(); }), @"sparkles") atIndex:links.count - 1];
    NSMutableArray<SGModRow *> *build = [NSMutableArray arrayWithObjects:updates, betas,
        SGStatRow(@"Version", ^NSString *{ return @(SG_VERSION); }),
        SGStatRow(@"Spotify", ^NSString *{ return spotify; }), nil];
    SGModRow *signedUntil = SGSigningExpiryRow();
    if (signedUntil) [build addObject:signedUntil];
    return [[SGModPage alloc] initWithTitle:@"Mod" intro:nil sections:@[
        SGSection(nil, build),
        SGSection(nil, links),
        SGSection(nil, @[
            withSymbol(SGActionRow(@"Export settings", nil, ^{ SGExportSettings(); }), @"square.and.arrow.up"),
            withSymbol(SGActionRow(@"Import settings", nil, ^{ SGImportSettings(); }), @"square.and.arrow.down"),
            withSymbol(SGActionRow(@"Share diagnostics", @"For a bug report: versions, ad counts, this launch's log and Spotify's config. Song names can show.",
                                   ^{ SGShareDiagnostics(); }), @"stethoscope"),
        ]),
        SGSection(nil, @[clearKeys, reset]),
    ] footer:nil];
}
