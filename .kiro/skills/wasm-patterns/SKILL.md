---
name: "WebAssembly Patterns"
version: "1.0.0"
description: "WebAssembly compilation from Rust/C++/Go, WASI, component model, and browser integration"
tags:
  - webassembly
  - wasm
  - wasi
  - rust
  - browser
---

# WebAssembly Patterns

## Kiedy używać
Aktywuj ten skill gdy:
- Kompilujesz kod do WebAssembly (`.wasm`, `.wat` files)
- Integrujesz WASM modules z JavaScript/TypeScript w przeglądarce
- Używasz WASI (WebAssembly System Interface) dla server-side WASM
- Pracujesz z Component Model i WIT (WebAssembly Interface Types)
- Optymalizujesz WASM binary size i performance
- Budujesz WASM z Rust (wasm-pack), C++ (Emscripten), lub Go (TinyGo)

## Instrukcje

### Rust → WASM (wasm-pack / wasm-bindgen)
1. `wasm-pack build --target web` — generuje `.wasm` + JS glue code
2. `#[wasm_bindgen]` attribute na public functions/structs — expose to JS
3. `wasm-bindgen` automatycznie konwertuje typy: String ↔ JsString, Vec<u8> ↔ Uint8Array
4. `web-sys` crate: bindings do Web APIs (DOM, fetch, canvas, WebGL)
5. `js-sys` crate: bindings do JavaScript built-ins (Array, Object, Promise)
6. `console_error_panic_hook` — lepsze error messages w browser console
7. `wee_alloc` lub brak allocator — minimize binary size
8. `#[wasm_bindgen(start)]` — function called on module instantiation

### C++ → WASM (Emscripten)
1. `emcc source.cpp -o output.js -s WASM=1` — compile z Emscripten
2. `EXPORTED_FUNCTIONS` — specify which C functions to expose
3. `MODULARIZE=1` — wrap w ES module zamiast global
4. `ALLOW_MEMORY_GROWTH=1` — dynamic memory (slower but flexible)
5. Embind: `EMSCRIPTEN_BINDINGS(module) { function("add", &add); }` — C++ to JS bindings
6. File system: `--preload-file assets/` — bundle files into virtual FS
7. Pthreads: `USE_PTHREADS=1` — SharedArrayBuffer required (COOP/COEP headers)

### Go → WASM (TinyGo)
1. `tinygo build -o main.wasm -target wasm ./main.go` — TinyGo produces smaller binaries than standard Go
2. Standard Go: `GOOS=js GOARCH=wasm go build -o main.wasm` — larger but full stdlib
3. `syscall/js` package: `js.Global()`, `js.FuncOf()` — interact with JavaScript
4. TinyGo WASI: `tinygo build -target wasi -o main.wasm` — server-side WASM
5. Garbage collection: TinyGo uses conservative GC, smaller footprint

### WASI (WebAssembly System Interface)
1. WASI provides POSIX-like capabilities: file I/O, env vars, clock, random
2. Capability-based security: module gets only explicitly granted permissions
3. Runtimes: Wasmtime, Wasmer, WasmEdge, Node.js (--experimental-wasi-unstable-preview1)
4. `wasmtime run --dir=./data module.wasm` — grant directory access
5. WASI Preview 2: component model, async, sockets, HTTP
6. Use cases: serverless functions, plugin systems, edge computing, sandboxed execution

### Component Model i WIT
1. WIT (WebAssembly Interface Types): IDL dla component interfaces
2. `world` defines what a component imports/exports
3. `interface` defines a set of functions and types
4. `wit-bindgen` generates bindings for Rust, C, Go, JS
5. Composition: combine multiple components into one
6. Virtualization: intercept and modify component imports

### Browser Integration
1. `WebAssembly.instantiateStreaming(fetch('module.wasm'))` — streaming compilation
2. Memory: `WebAssembly.Memory` — shared between JS and WASM, ArrayBuffer-backed
3. Tables: `WebAssembly.Table` — indirect function calls
4. Workers: run WASM in Web Workers for off-main-thread computation
5. SIMD: `wasm-opt --enable-simd` — 128-bit SIMD operations for data processing
6. Threads: SharedArrayBuffer + Atomics — requires COOP/COEP headers

### Optimization
1. `wasm-opt -O3 -o optimized.wasm input.wasm` — binaryen optimizer
2. `wasm-strip` — remove debug info, custom sections
3. Tree shaking: only export what's needed, LTO (Link-Time Optimization)
4. Lazy instantiation: load WASM module on demand, not at page load
5. Caching: `WebAssembly.compileStreaming` + IndexedDB cache compiled module
6. Size budget: aim for <100KB for web, larger OK for server-side

## Przykłady

### Rust wasm-bindgen
```rust
use wasm_bindgen::prelude::*;

#[wasm_bindgen]
pub struct ImageProcessor {
    width: u32,
    height: u32,
    pixels: Vec<u8>,
}

#[wasm_bindgen]
impl ImageProcessor {
    #[wasm_bindgen(constructor)]
    pub fn new(width: u32, height: u32) -> Self {
        console_error_panic_hook::set_once();
        Self { width, height, pixels: vec![0; (width * height * 4) as usize] }
    }

    pub fn grayscale(&mut self) {
        for chunk in self.pixels.chunks_exact_mut(4) {
            let gray = (0.299 * chunk[0] as f64
                + 0.587 * chunk[1] as f64
                + 0.114 * chunk[2] as f64) as u8;
            chunk[0] = gray;
            chunk[1] = gray;
            chunk[2] = gray;
        }
    }

    pub fn pixels_ptr(&self) -> *const u8 { self.pixels.as_ptr() }
}
```

### JS integration
```javascript
import init, { ImageProcessor } from './pkg/image_wasm.js';

async function processImage(imageData) {
  await init();
  const processor = new ImageProcessor(imageData.width, imageData.height);
  // Copy pixels to WASM memory
  const wasmMemory = new Uint8Array(memory.buffer, processor.pixels_ptr(), imageData.data.length);
  wasmMemory.set(imageData.data);
  processor.grayscale();
  // Read back
  imageData.data.set(wasmMemory);
  return imageData;
}
```

## Anty-wzorce

1. **Excessive JS↔WASM calls**: crossing boundary per pixel/element — fix: batch operations, pass arrays
2. **No streaming compilation**: `WebAssembly.compile(buffer)` zamiast streaming — fix: `instantiateStreaming(fetch(...))`
3. **Huge WASM binaries**: shipping 5MB+ to browser — fix: tree shaking, wasm-opt, split modules
4. **Ignoring memory management**: memory leaks w linear memory — fix: explicit free, RAII in Rust, destructor in C++
5. **No error handling across boundary**: panics in Rust crash silently — fix: `console_error_panic_hook`, Result types
6. **Blocking main thread**: heavy WASM computation on UI thread — fix: Web Workers
7. **Full stdlib in Go WASM**: standard Go compiler produces 2MB+ — fix: TinyGo for smaller binaries
8. **No COOP/COEP headers**: SharedArrayBuffer blocked without proper headers — fix: set `Cross-Origin-Opener-Policy` and `Cross-Origin-Embedder-Policy`
