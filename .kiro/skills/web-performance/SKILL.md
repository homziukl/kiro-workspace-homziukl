---
name: "Web Performance"
version: "1.0.0"
description: "Core Web Vitals, Lighthouse, bundle analysis, lazy loading, image optimization, code splitting, CDN"
tags:
  - performance
  - core-web-vitals
  - lighthouse
  - bundle-size
  - lazy-loading
  - code-splitting
---

# Web Performance

## Kiedy używać
Aktywuj ten skill gdy:
- Optymalizacja Core Web Vitals (LCP, FID/INP, CLS)
- Analiza bundle size (webpack-bundle-analyzer, source-map-explorer)
- Implementacja lazy loading, code splitting, dynamic imports
- Optymalizacja obrazów (format, compression, responsive images)
- Konfiguracja CDN, caching, preloading
- Praca z `webpack.config.*`, `vite.config.*`, `next.config.*`
- Audyt Lighthouse i naprawianie wyników

## Instrukcje

### Core Web Vitals

| Metric | Good | Needs Improvement | Poor | What It Measures |
|--------|------|-------------------|------|------------------|
| LCP | ≤ 2.5s | ≤ 4.0s | > 4.0s | Largest Contentful Paint — loading speed |
| INP | ≤ 200ms | ≤ 500ms | > 500ms | Interaction to Next Paint — responsiveness |
| CLS | ≤ 0.1 | ≤ 0.25 | > 0.25 | Cumulative Layout Shift — visual stability |

### LCP Optimization

Common LCP elements: hero image, heading text, video poster.

Fixes:
```html
<!-- Preload LCP image -->
<link rel="preload" as="image" href="/hero.webp" fetchpriority="high" />

<!-- Preconnect to CDN -->
<link rel="preconnect" href="https://cdn.example.com" />

<!-- Inline critical CSS -->
<style>/* above-the-fold styles */</style>
```

Server-side:
- Server-side rendering (SSR) or static generation (SSG) for initial HTML
- Edge caching with CDN (Cloudflare, CloudFront, Vercel Edge)
- Compress responses (Brotli > gzip)
- HTTP/2 or HTTP/3 for multiplexing

### INP Optimization
```javascript
// ❌ Bad: blocking the main thread
button.addEventListener('click', () => {
  heavyComputation();  // blocks for 500ms
  updateUI();
});

// ✅ Good: defer heavy work
button.addEventListener('click', () => {
  updateUI();  // immediate visual feedback
  requestIdleCallback(() => heavyComputation());
});

// ✅ Good: use Web Worker for heavy computation
const worker = new Worker('/heavy-worker.js');
worker.postMessage(data);
worker.onmessage = (e) => updateUI(e.data);
```

### CLS Optimization
```css
/* Always set dimensions on images and videos */
img, video { width: 100%; height: auto; aspect-ratio: 16/9; }

/* Reserve space for dynamic content */
.ad-slot { min-height: 250px; }
.skeleton { height: 200px; background: #f0f0f0; animation: pulse 1.5s infinite; }
```

Rules:
- Always set `width` and `height` on `<img>` and `<video>`
- Use `aspect-ratio` CSS for responsive containers
- Don't inject content above existing content (push-down)
- Use `transform` animations instead of `top`/`left`/`width`/`height`

### Code Splitting
```javascript
// Route-based splitting (React)
const Dashboard = React.lazy(() => import('./pages/Dashboard'));
const Settings = React.lazy(() => import('./pages/Settings'));

// Component-based splitting
const HeavyChart = React.lazy(() => import('./components/HeavyChart'));

// Next.js dynamic import
import dynamic from 'next/dynamic';
const Map = dynamic(() => import('./Map'), { ssr: false, loading: () => <Skeleton /> });
```

### Bundle Analysis
```bash
# Webpack
npx webpack-bundle-analyzer stats.json

# Vite
npx vite-bundle-visualizer

# Next.js
ANALYZE=true next build  # with @next/bundle-analyzer
```

Budget targets:
- Initial JS bundle: < 200KB gzipped
- Per-route chunk: < 50KB gzipped
- Total page weight: < 1MB (including images)

### Image Optimization
```html
<!-- Modern format with fallback -->
<picture>
  <source srcset="photo.avif" type="image/avif" />
  <source srcset="photo.webp" type="image/webp" />
  <img src="photo.jpg" alt="Description" loading="lazy" decoding="async" />
</picture>
```

Format comparison:
| Format | Compression | Browser Support | Use Case |
|--------|-------------|-----------------|----------|
| AVIF | Best (50% smaller than JPEG) | Chrome, Firefox | Photos, complex images |
| WebP | Great (25-35% smaller) | All modern | Universal fallback |
| JPEG | Good | Universal | Legacy fallback |
| PNG | Lossless | Universal | Transparency, icons |
| SVG | Vector | Universal | Icons, logos, illustrations |

### Caching Strategy
```
# Static assets (JS, CSS, images) — immutable, long cache
Cache-Control: public, max-age=31536000, immutable

# HTML pages — revalidate every time
Cache-Control: no-cache

# API responses — short cache with revalidation
Cache-Control: public, max-age=60, stale-while-revalidate=300
```

### Resource Hints
```html
<head>
  <!-- DNS prefetch for third-party domains -->
  <link rel="dns-prefetch" href="https://analytics.example.com" />

  <!-- Preconnect for critical third-party -->
  <link rel="preconnect" href="https://fonts.googleapis.com" crossorigin />

  <!-- Preload critical resources -->
  <link rel="preload" href="/fonts/inter.woff2" as="font" type="font/woff2" crossorigin />

  <!-- Prefetch next page (likely navigation) -->
  <link rel="prefetch" href="/dashboard" />
</head>
```

## Przykłady

### Example: Vite performance config
```javascript
// vite.config.ts
export default defineConfig({
  build: {
    rollupOptions: {
      output: {
        manualChunks: {
          vendor: ['react', 'react-dom'],
          charts: ['recharts', 'd3'],
        },
      },
    },
    cssCodeSplit: true,
    sourcemap: false,  // disable in production
  },
});
```

### Example: Next.js image optimization
```tsx
import Image from 'next/image';

<Image
  src="/hero.jpg"
  alt="Hero"
  width={1200}
  height={600}
  priority          // preload LCP image
  placeholder="blur" // show blur while loading
  sizes="(max-width: 768px) 100vw, 50vw"
/>
```

## Anty-wzorce

1. **No performance budget**: without targets, performance degrades over time
2. **Loading everything upfront**: lazy load below-the-fold content and non-critical JS
3. **Unoptimized images**: serving 4000px JPEG for a 400px thumbnail
4. **No caching headers**: every visit re-downloads all assets
5. **Render-blocking resources**: CSS/JS in `<head>` without async/defer
6. **Layout shifts from ads/embeds**: reserve space with explicit dimensions
7. **Too many third-party scripts**: each script adds DNS lookup, connection, download, parse
8. **No monitoring**: measure in the field (RUM), not just in lab (Lighthouse)
