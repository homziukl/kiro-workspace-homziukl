---
name: "Mobile CI/CD"
version: "1.0.0"
description: "Fastlane, EAS Build, code signing, TestFlight/Play Console, automated releases"
tags:
  - fastlane
  - eas-build
  - code-signing
  - testflight
  - play-console
  - mobile-deployment
---

# Mobile CI/CD

## Kiedy używać
Aktywuj ten skill gdy:
- Setting up automated mobile builds (Fastlane, EAS Build, Bitrise)
- Managing code signing (certificates, provisioning profiles, keystores)
- Automating TestFlight and Google Play Console uploads
- Implementing versioning and changelog automation
- Setting up beta distribution (TestFlight, Firebase App Distribution)
- Creating release pipelines with approval gates

## Instrukcje

### Fastlane Setup
```ruby
# fastlane/Fastfile
default_platform(:ios)

platform :ios do
  desc "Push a new beta build to TestFlight"
  lane :beta do
    increment_build_number
    build_app(scheme: "MyApp", export_method: "app-store")
    upload_to_testflight(skip_waiting_for_build_processing: true)
    slack(message: "iOS beta uploaded to TestFlight!")
  end

  desc "Push to App Store"
  lane :release do
    build_app(scheme: "MyApp", export_method: "app-store")
    upload_to_app_store(
      submit_for_review: true,
      automatic_release: false,
      force: true
    )
  end
end

platform :android do
  lane :beta do
    gradle(task: "clean bundleRelease")
    upload_to_play_store(track: "internal", aab: "app/build/outputs/bundle/release/app-release.aab")
  end
end
```

### EAS Build (Expo)
```json
// eas.json
{
  "build": {
    "development": {
      "developmentClient": true,
      "distribution": "internal"
    },
    "preview": {
      "distribution": "internal",
      "ios": { "simulator": false },
      "channel": "preview"
    },
    "production": {
      "autoIncrement": true,
      "channel": "production"
    }
  },
  "submit": {
    "production": {
      "ios": { "appleId": "...", "ascAppId": "..." },
      "android": { "serviceAccountKeyPath": "./google-sa.json", "track": "production" }
    }
  }
}
```

### Code Signing
```
iOS:
  Certificate: Apple Distribution Certificate (.p12)
  Provisioning Profile: App Store / Ad Hoc / Development
  Fastlane Match: git-based certificate management (shared across team)
    fastlane match appstore  # download or create certificates
    fastlane match adhoc

Android:
  Keystore: .jks or .keystore file (NEVER lose this — can't update app without it)
  Key alias + password: stored in CI secrets
  Google Play App Signing: Google manages production key, you upload with upload key

CI secrets needed:
  iOS: MATCH_PASSWORD, APPLE_ID, APP_STORE_CONNECT_API_KEY
  Android: KEYSTORE_BASE64, KEYSTORE_PASSWORD, KEY_ALIAS, KEY_PASSWORD
```

### Version Management
```
Semantic versioning: MAJOR.MINOR.PATCH (1.2.3)
Build number: auto-increment in CI (monotonically increasing)

iOS: CFBundleShortVersionString (1.2.3) + CFBundleVersion (42)
Android: versionName (1.2.3) + versionCode (42)

Automation:
  fastlane increment_build_number
  eas build --auto-submit --auto-increment
```

### Release Pipeline
```
Feature branch → PR → merge to develop
  ↓
develop → CI builds → internal testing (TestFlight internal / Firebase)
  ↓
Release branch → QA testing → external beta (TestFlight external / Play internal)
  ↓
Tag release → production build → App Store / Play Store submission
  ↓
Review → approval → phased rollout (10% → 50% → 100%)
```

## Przykłady

### Example: GitHub Actions mobile CI
```yaml
jobs:
  ios-build:
    runs-on: macos-latest
    steps:
      - uses: actions/checkout@v4
      - uses: ruby/setup-ruby@v1
        with: { ruby-version: '3.2', bundler-cache: true }
      - run: bundle exec fastlane ios beta
        env:
          MATCH_PASSWORD: ${{ secrets.MATCH_PASSWORD }}
          APP_STORE_CONNECT_API_KEY: ${{ secrets.ASC_API_KEY }}
```

## Anty-wzorce

1. **Manual code signing**: use Fastlane Match or EAS — manual certificate management is error-prone
2. **Building on developer machines**: always build in CI — reproducible, auditable, no "works on my machine"
3. **No build number automation**: manual build numbers cause conflicts — auto-increment in CI
4. **Losing Android keystore**: back up keystore securely — without it, you cannot update your app
5. **No phased rollout**: release to 100% immediately risks widespread issues — use staged rollout
6. **Skipping beta testing**: always run internal beta before production — catch device-specific issues
