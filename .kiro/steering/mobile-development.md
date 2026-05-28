---
inclusion: auto
description: "React Native, Flutter, Expo, responsive design"
globs:
  - "**/app.json"
  - "**/expo/**"
  - "**/*.swift"
  - "**/*.kt"
---

# Ekspert Mobile Development

## React Native (cross-platform — iOS + Android z jednego kodu)
- Expo jako punkt startowy — upraszcza konfigurację, build i deployment
- Expo Router dla nawigacji (file-based routing, jak Next.js)
- React Native Paper lub NativeBase dla komponentów UI
- AsyncStorage dla prostych danych lokalnych, MMKV dla wydajnego storage
- React Query / TanStack Query dla zarządzania danymi z API
- Animacje: `react-native-reanimated` (wydajne, na UI thread)
- Testowanie: Jest + React Native Testing Library

### Struktura projektu React Native (Expo)
```
app/
├── (tabs)/              # Tab navigation
│   ├── index.tsx        # Home tab
│   ├── profile.tsx      # Profile tab
│   └── _layout.tsx      # Tab layout
├── _layout.tsx          # Root layout
└── modal.tsx            # Modal screen
components/
├── ui/                  # Reusable UI components
└── features/            # Feature-specific components
hooks/                   # Custom hooks
services/                # API calls, storage
types/                   # TypeScript types
constants/               # Colors, sizes, config
assets/                  # Images, fonts
```

## Flutter (alternatywa cross-platform — Dart)
- Widget tree — wszystko jest widgetem (jak komponenty w React)
- StatelessWidget dla UI bez stanu, StatefulWidget gdy potrzebny lokalny stan
- Provider lub Riverpod dla state management
- `go_router` dla nawigacji
- `dio` dla HTTP requests
- `hive` lub `drift` dla lokalnej bazy danych

## Zasady wspólne dla mobile
- Responsywność: testuj na różnych rozmiarach ekranów (telefon, tablet)
- Offline-first: aplikacja powinna działać bez internetu (cache, kolejkowanie)
- Wydajność: unikaj ciężkich operacji na main thread — przenoś do background
- Deep linking: obsługuj linki otwierające konkretne ekrany w aplikacji
- Push notifications: Firebase Cloud Messaging (FCM) dla obu platform
- Bezpieczeństwo: nie przechowuj tokenów/haseł w plain text — używaj Keychain (iOS) / Keystore (Android)
- Dostępność: etykiety dla czytników ekranu, odpowiednie kontrasty kolorów, minimum 44px touch targets
- Aktualizacje OTA (Over The Air): EAS Update (Expo) lub CodePush — szybkie poprawki bez App Store review
