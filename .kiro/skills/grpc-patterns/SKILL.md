---
name: "gRPC Patterns"
version: "1.0.0"
description: "Protobuf schema design, streaming patterns, interceptors, and load balancing for gRPC"
tags:
  - grpc
  - protobuf
  - streaming
  - microservices
  - rpc
---

# gRPC Patterns

## Kiedy używać
Aktywuj ten skill gdy:
- Projektujesz `.proto` files (Protocol Buffers schema)
- Implementujesz gRPC services (server i client)
- Konfigurujesz streaming (unary, server, client, bidirectional)
- Tworzysz interceptors (middleware) dla auth, logging, metrics
- Optymalizujesz load balancing i connection management
- Pracujesz z gRPC w Go, Rust, Java, Python, TypeScript

## Instrukcje

### Protobuf Schema Design
1. `syntax = "proto3";` — zawsze proto3 (nie proto2)
2. Package naming: `package company.service.v1;` — reverse domain, versioned
3. Message naming: PascalCase, fields snake_case: `message UserProfile { string first_name = 1; }`
4. Field numbers: 1-15 use 1 byte (use for frequent fields), 16-2047 use 2 bytes
5. Reserved fields: `reserved 2, 15, 9 to 11; reserved "foo", "bar";` — prevent reuse after deletion
6. Enums: first value MUST be 0 (default), prefix values with enum name: `enum Status { STATUS_UNSPECIFIED = 0; STATUS_ACTIVE = 1; }`
7. `oneof` dla mutually exclusive fields, `map<string, Value>` dla key-value
8. Well-known types: `google.protobuf.Timestamp`, `google.protobuf.Duration`, `google.protobuf.Empty`
9. Wrapper types: `google.protobuf.StringValue` — distinguishes "not set" from empty string
10. Service definition: `service UserService { rpc GetUser(GetUserRequest) returns (GetUserResponse); }`

### RPC Patterns
1. Unary: request → response (most common, like REST)
2. Server streaming: request → stream of responses (real-time feeds, large datasets)
3. Client streaming: stream of requests → response (file upload, aggregation)
4. Bidirectional streaming: stream ↔ stream (chat, real-time collaboration)
5. Request/Response naming: `rpc MethodName(MethodNameRequest) returns (MethodNameResponse)` — dedicated per RPC
6. Pagination: `string page_token`, `int32 page_size` w request, `string next_page_token` w response
7. Field masks: `google.protobuf.FieldMask` dla partial updates (like PATCH)

### Interceptors (Middleware)
1. Unary interceptors: pre/post processing dla single request/response
2. Stream interceptors: wrap stream dla ongoing communication
3. Chain order matters: auth → logging → metrics → handler
4. Server interceptors: authentication, authorization, rate limiting, request validation
5. Client interceptors: retry logic, timeout, metadata injection, tracing
6. Metadata: gRPC equivalent of HTTP headers — `metadata.MD{"authorization": ["Bearer token"]}`
7. Error handling: `status.Errorf(codes.NotFound, "user %s not found", id)` — use proper gRPC status codes

### Load Balancing
1. Client-side LB: `grpc.WithDefaultServiceConfig(roundRobinConfig)` — client picks backend
2. Proxy LB: Envoy, nginx, HAProxy — transparent to client
3. Look-aside LB: external LB service (gRPC-LB protocol)
4. Service discovery: DNS SRV records, Consul, etcd, Kubernetes Service
5. Connection management: gRPC uses HTTP/2 — single connection, multiplexed streams
6. Keepalive: `grpc.KeepaliveParams` — detect dead connections
7. Retry policy: `retryPolicy` w service config — automatic retries z backoff
8. Hedging: send same request to multiple backends, use first response

### Performance
1. Connection pooling: reuse connections, don't create per-request
2. Compression: `grpc.UseCompressor(gzip.Name)` — reduce bandwidth
3. Deadline propagation: always set deadlines, propagate through call chain
4. Flow control: HTTP/2 flow control prevents overwhelming slow consumers
5. Binary protocol: protobuf is 3-10x smaller than JSON, faster serialization

## Przykłady

### Proto file
```protobuf
syntax = "proto3";
package myapp.users.v1;

import "google/protobuf/timestamp.proto";
import "google/protobuf/field_mask.proto";

service UserService {
  rpc GetUser(GetUserRequest) returns (User);
  rpc ListUsers(ListUsersRequest) returns (ListUsersResponse);
  rpc UpdateUser(UpdateUserRequest) returns (User);
  rpc WatchUsers(WatchUsersRequest) returns (stream UserEvent);
}

message User {
  string id = 1;
  string name = 2;
  string email = 3;
  google.protobuf.Timestamp created_at = 4;
}

message ListUsersRequest {
  int32 page_size = 1;
  string page_token = 2;
}

message ListUsersResponse {
  repeated User users = 1;
  string next_page_token = 2;
}

message UpdateUserRequest {
  User user = 1;
  google.protobuf.FieldMask update_mask = 2;
}
```

### Go interceptor
```go
func authInterceptor(ctx context.Context, req interface{},
    info *grpc.UnaryServerInfo, handler grpc.UnaryHandler,
) (interface{}, error) {
    md, ok := metadata.FromIncomingContext(ctx)
    if !ok {
        return nil, status.Error(codes.Unauthenticated, "no metadata")
    }
    token := md.Get("authorization")
    if len(token) == 0 {
        return nil, status.Error(codes.Unauthenticated, "no token")
    }
    claims, err := validateToken(token[0])
    if err != nil {
        return nil, status.Error(codes.Unauthenticated, "invalid token")
    }
    ctx = context.WithValue(ctx, claimsKey, claims)
    return handler(ctx, req)
}
```

## Anty-wzorce

1. **Reusing field numbers**: deleting field and reusing its number — fix: `reserved` fields
2. **No deadlines**: calls without timeout hang forever — fix: always `ctx, cancel := context.WithTimeout()`
3. **Large messages**: >4MB messages (default limit) — fix: streaming, chunking, increase limit only if necessary
4. **REST-style design**: CRUD-only RPCs — fix: design around domain operations, not resources
5. **Ignoring status codes**: returning `codes.Internal` for everything — fix: proper codes (NotFound, InvalidArgument, etc.)
6. **No versioning**: breaking changes in proto — fix: package versioning `v1`, `v2`, backward compatibility
7. **Blocking streams**: not reading from stream fast enough — fix: proper flow control, buffering
8. **Global interceptors for everything**: one interceptor doing auth+logging+metrics — fix: separate interceptors, chain them
