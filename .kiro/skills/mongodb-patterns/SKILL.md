---
name: "MongoDB Patterns"
version: "1.0.0"
description: "Schema design, aggregation pipeline, indexing, change streams, transactions, Atlas"
tags:
  - mongodb
  - nosql
  - aggregation
  - schema-design
  - change-streams
  - atlas
---

# MongoDB Patterns

## Kiedy używać
Aktywuj ten skill gdy:
- Projektowanie schema MongoDB (embedding vs referencing)
- Budowanie aggregation pipelines (group, lookup, unwind)
- Optymalizacja indeksów (compound, text, geospatial, partial)
- Implementacja change streams do real-time event processing
- Konfiguracja transakcji multi-document
- Praca z MongoDB Atlas (search, vector search, triggers)
- Pliki `**/mongo/**`, `*.mongo.*` aktywują ten skill

## Instrukcje

### Schema Design — Embedding vs Referencing
| Pattern | When to Use | Example |
|---------|-------------|---------|
| Embed | Data accessed together, 1:1 or 1:few | Address inside User document |
| Reference | Data accessed independently, 1:many, many:many | Orders referencing Product IDs |
| Hybrid | Embed summary, reference full data | Order embeds product name+price, references full product |

```javascript
// Embedding — address belongs to user, always fetched together
{
  _id: ObjectId("..."),
  name: "Alice",
  email: "alice@example.com",
  address: {
    street: "123 Main St",
    city: "Springfield",
    zip: "62701"
  }
}

// Referencing — orders are separate, can grow unbounded
{
  _id: ObjectId("..."),
  userId: ObjectId("user_id"),
  items: [
    { productId: ObjectId("prod_1"), quantity: 2, price: 29.99 },
    { productId: ObjectId("prod_2"), quantity: 1, price: 49.99 }
  ],
  total: 109.97,
  status: "shipped"
}
```

### Schema Design Patterns
**Bucket Pattern** — group time-series data into buckets:
```javascript
// Instead of one document per measurement:
{ sensorId: "temp-1", value: 22.5, timestamp: ISODate("2024-01-15T10:00:00Z") }

// Bucket: one document per hour with array of measurements
{
  sensorId: "temp-1",
  bucket: ISODate("2024-01-15T10:00:00Z"),
  measurements: [
    { value: 22.5, offset: 0 },
    { value: 22.7, offset: 60 },
    { value: 22.3, offset: 120 }
  ],
  count: 3,
  sum: 67.5  // pre-computed for fast aggregation
}
```

**Computed Pattern** — pre-compute expensive calculations:
```javascript
{
  productId: "widget-42",
  reviews: [/* ... */],
  // Pre-computed on write, not on every read
  reviewStats: {
    count: 142,
    averageRating: 4.3,
    distribution: { 1: 5, 2: 8, 3: 15, 4: 52, 5: 62 }
  }
}
```

### Aggregation Pipeline
```javascript
// Sales report: total revenue per category, last 30 days
db.orders.aggregate([
  // Stage 1: Filter recent orders
  { $match: {
    createdAt: { $gte: new Date(Date.now() - 30 * 24 * 60 * 60 * 1000) },
    status: "completed"
  }},
  // Stage 2: Unwind items array
  { $unwind: "$items" },
  // Stage 3: Lookup product details
  { $lookup: {
    from: "products",
    localField: "items.productId",
    foreignField: "_id",
    as: "product"
  }},
  { $unwind: "$product" },
  // Stage 4: Group by category
  { $group: {
    _id: "$product.category",
    totalRevenue: { $sum: { $multiply: ["$items.quantity", "$items.price"] } },
    orderCount: { $sum: 1 },
    avgOrderValue: { $avg: { $multiply: ["$items.quantity", "$items.price"] } }
  }},
  // Stage 5: Sort by revenue
  { $sort: { totalRevenue: -1 } },
  // Stage 6: Format output
  { $project: {
    category: "$_id",
    totalRevenue: { $round: ["$totalRevenue", 2] },
    orderCount: 1,
    avgOrderValue: { $round: ["$avgOrderValue", 2] }
  }}
]);
```

### Indexing Strategies
```javascript
// Compound index — order matters! Follows ESR rule (Equality, Sort, Range)
db.orders.createIndex({ status: 1, createdAt: -1, total: 1 });
// Supports: find({status: "active"}).sort({createdAt: -1})
// Does NOT support: find({total: {$gt: 100}}).sort({createdAt: -1})

// Text index — full-text search
db.products.createIndex({ name: "text", description: "text" });
db.products.find({ $text: { $search: "wireless headphones" } });

// Partial index — index only matching documents (saves space)
db.orders.createIndex(
  { createdAt: -1 },
  { partialFilterExpression: { status: "active" } }
);

// TTL index — auto-delete expired documents
db.sessions.createIndex({ expiresAt: 1 }, { expireAfterSeconds: 0 });
```

### Change Streams (real-time events)
```javascript
// Watch for changes on a collection
const changeStream = db.orders.watch([
  { $match: { "fullDocument.status": "shipped" } }
]);

changeStream.on("change", (change) => {
  console.log(`Order ${change.fullDocument._id} shipped!`);
  notifyCustomer(change.fullDocument);
});

// Resume after disconnect using resume token
const resumeToken = change._id;
const stream = db.orders.watch([], { resumeAfter: resumeToken });
```

### Multi-Document Transactions
```javascript
const session = client.startSession();
try {
  session.startTransaction();

  await db.accounts.updateOne(
    { _id: fromAccount },
    { $inc: { balance: -amount } },
    { session }
  );
  await db.accounts.updateOne(
    { _id: toAccount },
    { $inc: { balance: amount } },
    { session }
  );
  await db.transactions.insertOne(
    { from: fromAccount, to: toAccount, amount, date: new Date() },
    { session }
  );

  await session.commitTransaction();
} catch (error) {
  await session.abortTransaction();
  throw error;
} finally {
  session.endSession();
}
```

### Atlas Search (full-text + vector)
```javascript
// Atlas Search index definition
{
  "mappings": {
    "dynamic": false,
    "fields": {
      "title": { "type": "string", "analyzer": "lucene.standard" },
      "description": { "type": "string", "analyzer": "lucene.english" },
      "embedding": { "type": "knnVector", "dimensions": 1536, "similarity": "cosine" }
    }
  }
}

// Vector search (RAG pattern)
db.products.aggregate([
  { $vectorSearch: {
    index: "vector_index",
    path: "embedding",
    queryVector: [0.1, 0.2, ...],  // from embedding model
    numCandidates: 100,
    limit: 10
  }}
]);
```

## Przykłady

### Example: E-commerce product catalog
- Products: embedded variants (size, color), referenced categories
- Reviews: separate collection with productId reference (unbounded growth)
- Inventory: bucket pattern per warehouse per day

### Example: Explain plan analysis
```javascript
db.orders.find({ status: "active", total: { $gt: 100 } })
  .sort({ createdAt: -1 })
  .explain("executionStats");
// Check: totalDocsExamined vs nReturned — ratio should be close to 1:1
// If ratio is high → missing index or inefficient query
```

### Example: Mongoose schema with validation
```typescript
const orderSchema = new Schema({
  userId: { type: Schema.Types.ObjectId, ref: 'User', required: true, index: true },
  items: [{
    productId: { type: Schema.Types.ObjectId, ref: 'Product', required: true },
    quantity: { type: Number, required: true, min: 1 },
    price: { type: Number, required: true, min: 0 },
  }],
  status: { type: String, enum: ['draft', 'placed', 'shipped', 'delivered'], default: 'draft' },
  total: { type: Number, required: true, min: 0 },
}, { timestamps: true });
```

## Anty-wzorce

1. **Unbounded arrays**: embedding thousands of items in one document hits 16MB limit — use referencing
2. **No indexes on query fields**: collection scans on large collections are extremely slow
3. **$lookup in hot paths**: joins are expensive in MongoDB — denormalize for read-heavy queries
4. **Ignoring the ESR rule**: compound index field order matters — Equality first, then Sort, then Range
5. **Using transactions for everything**: MongoDB is designed for single-document atomicity — restructure schema first
6. **No schema validation**: schemaless doesn't mean no rules — use JSON Schema validation
7. **Storing large files in documents**: use GridFS or S3 for files >1MB
8. **Not using change streams for events**: polling the database is wasteful — change streams are push-based
