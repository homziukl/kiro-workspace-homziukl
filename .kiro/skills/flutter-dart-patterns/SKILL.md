---
name: "Flutter Dart Patterns"
version: "1.0.0"
description: "Widget composition, state management (Riverpod/Bloc), platform channels, and Dart 3 patterns"
tags:
  - flutter
  - dart
  - riverpod
  - bloc
  - mobile
---

# Flutter Dart Patterns

## Kiedy używać
Aktywuj ten skill gdy:
- Piszesz lub przeglądasz kod Flutter/Dart (`.dart`, `pubspec.yaml`)
- Projektujesz widget tree i composition
- Implementujesz state management (Riverpod, Bloc, Provider)
- Tworzysz platform channels (native iOS/Android integration)
- Używasz Dart 3 features (records, patterns, sealed classes)
- Optymalizujesz performance Flutter app

## Instrukcje

### Widget Composition
1. Composition over inheritance — buduj złożone UI z małych, reusable widgets
2. `StatelessWidget` gdy widget nie ma mutable state, `StatefulWidget` gdy potrzebuje
3. Extract widgets do osobnych klas gdy: >30 linii build(), reusable, ma własny state
4. `const` constructors gdzie możliwe — Flutter skipuje rebuild const widgets
5. Keys: `ValueKey` dla list items, `GlobalKey` dla cross-widget access (używaj oszczędnie)
6. `Builder` pattern: `LayoutBuilder`, `AnimatedBuilder` — rebuild only what changes
7. Sliver widgets dla custom scroll behavior: `SliverList`, `SliverGrid`, `SliverAppBar`

### State Management — Riverpod
1. `Provider` dla read-only values, `StateProvider` dla simple mutable state
2. `NotifierProvider` (Riverpod 2.0) dla complex state z methods
3. `FutureProvider` / `AsyncNotifierProvider` dla async data
4. `ref.watch()` w build — rebuilds on change; `ref.read()` w callbacks — one-time read
5. `autoDispose` modifier — cleanup when no longer listened to
6. Family modifier: `userProvider(userId)` — parameterized providers
7. Provider overrides w testach: `ProviderScope(overrides: [...])`

### State Management — Bloc
1. `Bloc<Event, State>` dla event-driven state, `Cubit<State>` dla simpler cases
2. Events: sealed classes, States: sealed classes z `copyWith()`
3. `BlocProvider` dla dependency injection, `BlocBuilder` dla UI rebuild
4. `BlocListener` dla side effects (navigation, snackbar), `BlocConsumer` dla oba
5. `Emitter.forEach` dla stream subscriptions w Bloc
6. Testing: `blocTest()` z `act`, `expect`, `verify`

### Platform Channels
1. `MethodChannel` dla request/response communication z native
2. `EventChannel` dla streaming data z native (sensors, location)
3. `BasicMessageChannel` dla simple message passing
4. Codec: `StandardMessageCodec` (default), `JSONMessageCodec` dla JSON
5. Error handling: `PlatformException` na Dart side, odpowiedni error na native
6. Pigeon package: type-safe code generation dla platform channels

### Dart 3 Features
1. Records: `(String, int) pair = ('hello', 42);` — lightweight tuples
2. Patterns: destructuring, switch expressions, guard clauses
3. Sealed classes: `sealed class Shape {}` — exhaustive pattern matching
4. Class modifiers: `final`, `base`, `interface`, `sealed`, `mixin`
5. Switch expressions: `final result = switch (shape) { Circle() => ..., Square() => ... };`
6. If-case: `if (json case {'name': String name}) { ... }`
7. Null-aware elements: `[if (item != null) item]` w collection literals

### Performance
1. `const` widgets — skip rebuild entirely
2. `RepaintBoundary` — isolate expensive paint operations
3. `ListView.builder` zamiast `ListView` — lazy rendering
4. Image caching: `cached_network_image` package
5. Avoid `setState` high in tree — push state down, use selective rebuilds
6. DevTools: Performance overlay, Widget inspector, Memory profiler

## Przykłady

### Riverpod AsyncNotifier
```dart
@riverpod
class UserList extends _$UserList {
  @override
  Future<List<User>> build() async {
    return ref.watch(userRepositoryProvider).fetchAll();
  }

  Future<void> addUser(User user) async {
    state = const AsyncLoading();
    state = await AsyncValue.guard(() async {
      await ref.read(userRepositoryProvider).create(user);
      return ref.read(userRepositoryProvider).fetchAll();
    });
  }
}
```

### Dart 3 sealed class + pattern matching
```dart
sealed class AuthState {}
class Authenticated extends AuthState {
  final User user;
  Authenticated(this.user);
}
class Unauthenticated extends AuthState {}
class AuthLoading extends AuthState {}

Widget buildAuth(AuthState state) => switch (state) {
  Authenticated(:final user) => HomeScreen(user: user),
  Unauthenticated() => LoginScreen(),
  AuthLoading() => const CircularProgressIndicator(),
};
```

### Reusable widget with composition
```dart
class UserCard extends StatelessWidget {
  const UserCard({super.key, required this.user, this.onTap});
  final User user;
  final VoidCallback? onTap;

  @override
  Widget build(BuildContext context) {
    return Card(
      child: ListTile(
        leading: CircleAvatar(backgroundImage: NetworkImage(user.avatarUrl)),
        title: Text(user.name),
        subtitle: Text(user.email),
        onTap: onTap,
      ),
    );
  }
}
```

## Anty-wzorce

1. **Mega build methods**: 200+ linii w jednym `build()` — fix: extract sub-widgets
2. **setState na root**: `setState` w top-level widget rebuilds entire tree — fix: push state down, use state management
3. **Mutable state w StatelessWidget**: przechowywanie state poza framework — fix: `StatefulWidget` lub state management
4. **Ignoring const**: brak `const` constructors — fix: dodaj `const` gdzie możliwe, lint rule `prefer_const_constructors`
5. **Platform channel bez error handling**: brak try/catch na `invokeMethod` — fix: zawsze handle `PlatformException`
6. **Provider w build**: tworzenie provider/controller w `build()` — fix: `initState()`, `ref.watch()`, `BlocProvider`
7. **Deep widget nesting**: 10+ levels of nesting — fix: extract widgets, use composition
8. **Blocking UI thread**: heavy computation na main isolate — fix: `compute()`, `Isolate.spawn()`
