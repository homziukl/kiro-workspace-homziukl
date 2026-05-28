---
name: "React Native Advanced"
version: "1.0.0"
description: "Native modules, Hermes engine, Fabric renderer, TurboModules, performance profiling, platform-specific code"
tags:
  - react-native
  - hermes
  - fabric
  - turbomodules
  - mobile
  - native-modules
  - performance
---

# React Native Advanced

## Kiedy używać
Aktywuj ten skill gdy:
- Building native modules (bridging native iOS/Android code)
- Optimizing React Native performance (Hermes, Fabric, TurboModules)
- Profiling and debugging performance issues (Flipper, Systrace)
- Writing platform-specific code (iOS vs Android differences)
- Migrating to New Architecture (Fabric + TurboModules)
- Handling complex navigation, animations, and gestures

## Instrukcje

### New Architecture Overview
```
Old Architecture:
  JS Thread ←→ Bridge (JSON serialization) ←→ Native Thread
  Problem: async, serialization overhead, no synchronous calls

New Architecture:
  JS Thread ←→ JSI (JavaScript Interface) ←→ Native Thread
  Benefits: synchronous calls, no serialization, shared memory

Components:
  Hermes: optimized JS engine (bytecode precompilation, smaller bundle)
  Fabric: new rendering system (synchronous layout, concurrent features)
  TurboModules: lazy-loaded native modules via JSI (no bridge)
  Codegen: type-safe native code generation from JS specs
```

### Native Module (TurboModule)
```typescript
// specs/NativeCalculator.ts
import { TurboModule, TurboModuleRegistry } from 'react-native';

export interface Spec extends TurboModule {
  multiply(a: number, b: number): number;  // synchronous!
  fetchData(url: string): Promise<string>;  // async
}

export default TurboModuleRegistry.getEnforcing<Spec>('Calculator');
```

### Performance Profiling
```
Tools:
  Flipper: React DevTools, network inspector, layout inspector
  Systrace: low-level Android performance tracing
  Hermes profiler: JS execution profiling (Chrome DevTools format)
  React DevTools Profiler: component render analysis

Common bottlenecks:
  1. JS thread blocking: heavy computation → move to native or web worker
  2. Bridge traffic: frequent small messages → batch updates
  3. Re-renders: missing React.memo, inline functions in props
  4. Large lists: use FlashList instead of FlatList for >100 items
  5. Images: use FastImage for caching, resize before display
  6. Animations: use Reanimated (runs on UI thread, not JS thread)
```

### Platform-Specific Code
```typescript
// File-based: Component.ios.tsx / Component.android.tsx
// RN auto-resolves based on platform

// Inline:
import { Platform } from 'react-native';
const styles = {
  shadow: Platform.select({
    ios: { shadowColor: '#000', shadowOffset: { width: 0, height: 2 } },
    android: { elevation: 4 },
  }),
};

// Native module availability check
if (Platform.OS === 'ios' && parseInt(Platform.Version, 10) >= 16) {
  // iOS 16+ specific feature
}
```

### Animation with Reanimated
```typescript
import Animated, {
  useSharedValue, useAnimatedStyle, withSpring
} from 'react-native-reanimated';

function AnimatedCard() {
  const scale = useSharedValue(1);
  const animatedStyle = useAnimatedStyle(() => ({
    transform: [{ scale: withSpring(scale.value) }],
  }));

  return (
    <Animated.View style={animatedStyle}
      onTouchStart={() => { scale.value = 0.95; }}
      onTouchEnd={() => { scale.value = 1; }}
    />
  );
}
```

## Przykłady

### Example: Enabling New Architecture
```javascript
// android/gradle.properties
newArchEnabled=true

// ios/Podfile
ENV['RCT_NEW_ARCH_ENABLED'] = '1'

// Rebuild
cd ios && pod install && cd ..
npx react-native run-ios
npx react-native run-android
```

## Anty-wzorce

1. **Bridge for frequent updates**: animations, gestures, scroll events should use Reanimated/JSI, not bridge
2. **FlatList for large lists**: use FlashList (Shopify) — 5-10x better performance for >100 items
3. **Inline styles in render**: create StyleSheet.create() outside component — avoids object recreation
4. **console.log in production**: remove all console.* — they serialize to bridge and slow JS thread
5. **Ignoring Hermes**: always enable Hermes — smaller bundle, faster startup, better memory
6. **No error boundaries**: native crashes are hard to debug — wrap screens in error boundaries
7. **Synchronous storage on JS thread**: use MMKV instead of AsyncStorage for frequent reads
