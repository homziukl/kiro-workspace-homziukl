---
name: "File Processing"
version: "1.0.0"
description: "CSV/Excel (pandas, Papa Parse), PDF (ReportLab, Puppeteer), image (Sharp, Pillow), upload patterns, format conversion"
tags:
  - file-processing
  - csv
  - excel
  - pdf
  - image-processing
  - upload
  - format-conversion
---

# File Processing

## Kiedy używać
Aktywuj ten skill gdy:
- Parsing and generating CSV/Excel files (pandas, Papa Parse, ExcelJS)
- Generating PDF reports (ReportLab, Puppeteer, jsPDF)
- Processing images (Sharp, Pillow — resize, crop, convert)
- Implementing file upload patterns (multipart, presigned URLs, chunked)
- Converting between file formats
- Handling large file processing (streaming, chunking)

## Instrukcje

### CSV/Excel Processing
```python
# Python: pandas
import pandas as pd
df = pd.read_csv('data.csv', encoding='utf-8-sig')
df = pd.read_excel('data.xlsx', sheet_name='Sheet1')
df.to_csv('output.csv', index=False)
df.to_excel('output.xlsx', index=False, engine='openpyxl')
```

```typescript
// Node.js: Papa Parse (CSV) + ExcelJS (Excel)
import Papa from 'papaparse';
const result = Papa.parse(csvString, { header: true, dynamicTyping: true });

import ExcelJS from 'exceljs';
const workbook = new ExcelJS.Workbook();
await workbook.xlsx.readFile('data.xlsx');
const sheet = workbook.getWorksheet('Sheet1');
```

### PDF Generation
```python
# Python: ReportLab
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
c = canvas.Canvas("report.pdf", pagesize=A4)
c.drawString(72, 750, "Monthly Report")
c.save()

# Python: WeasyPrint (HTML → PDF)
from weasyprint import HTML
HTML(string=html_content).write_pdf('report.pdf')
```

```typescript
// Node.js: Puppeteer (HTML → PDF)
const browser = await puppeteer.launch();
const page = await browser.newPage();
await page.setContent(htmlContent);
await page.pdf({ path: 'report.pdf', format: 'A4', margin: { top: '1cm' } });
await browser.close();
```

### Image Processing
```typescript
// Node.js: Sharp (fastest)
import sharp from 'sharp';
await sharp('input.jpg')
  .resize(800, 600, { fit: 'cover' })
  .webp({ quality: 80 })
  .toFile('output.webp');

// Thumbnail generation
await sharp(buffer)
  .resize(200, 200, { fit: 'cover', position: 'center' })
  .jpeg({ quality: 70 })
  .toBuffer();
```

```python
# Python: Pillow
from PIL import Image
img = Image.open('input.jpg')
img.thumbnail((800, 600))
img.save('output.webp', 'WEBP', quality=80)
```

### File Upload Patterns
```
Direct upload (small files <10MB):
  Client → multipart/form-data → Server → Storage

Presigned URL (large files, S3):
  Client → request URL → Server generates presigned URL
  Client → PUT directly to S3 → S3 notifies server (Lambda/webhook)

Chunked upload (very large files):
  Client splits file → uploads chunks → server reassembles
  Libraries: tus-js-client (resumable), Uppy

Validation:
  - Check MIME type (magic bytes, not just extension)
  - Limit file size (server-side enforcement)
  - Scan for malware (ClamAV)
  - Sanitize filenames (remove special chars, limit length)
```

## Przykłady

### Example: S3 presigned upload
```typescript
import { S3Client, PutObjectCommand } from '@aws-sdk/client-s3';
import { getSignedUrl } from '@aws-sdk/s3-request-presigner';

const command = new PutObjectCommand({
  Bucket: 'uploads', Key: `${userId}/${filename}`,
  ContentType: mimeType,
});
const uploadUrl = await getSignedUrl(s3, command, { expiresIn: 300 });
// Return uploadUrl to client → client PUTs file directly to S3
```

## Anty-wzorce

1. **Loading entire file into memory**: stream large files — use readable streams and pipes
2. **Trusting file extension**: validate MIME type from magic bytes — extensions can be spoofed
3. **No file size limits**: always enforce server-side limits — client-side limits are bypassable
4. **Storing uploads on app server**: use object storage (S3, GCS) — app servers are ephemeral
5. **Synchronous processing**: large file processing should be async (queue + worker)
6. **No virus scanning**: scan uploaded files before processing — ClamAV or cloud-based scanning
