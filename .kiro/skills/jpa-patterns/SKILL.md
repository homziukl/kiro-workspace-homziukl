---
name: "JPA Patterns"
version: "1.0.0"
description: "JPA/Hibernate entity mapping, lazy vs eager, N+1 prevention, criteria queries, second-level cache"
tags:
  - jpa
  - hibernate
  - orm
  - n-plus-one
  - entity-mapping
---

# JPA Patterns

## Kiedy używać
Przy pracy z JPA/Hibernate. Aktywuj ten skill gdy:
- Projektujesz entity mapping (relacje, inheritance)
- Diagnozujesz N+1 query problem
- Optymalizujesz zapytania JPA (JOIN FETCH, EntityGraph)
- Konfigurujesz second-level cache
- Piszesz custom queries (JPQL, Criteria API)

## Instrukcje
1. **Lazy loading**: `FetchType.LAZY` domyślnie dla `@OneToMany` i `@ManyToMany` — ładuj on-demand
2. **N+1 prevention**: `JOIN FETCH` w JPQL, `@EntityGraph` na repository methods, `@BatchSize`
3. **Entity design**: `@Entity` z `@Id` + `@GeneratedValue`, `equals()`/`hashCode()` na business key
4. **Relationships**: `@ManyToOne` (EAGER domyślnie → zmień na LAZY), `@OneToMany(mappedBy=...)`
5. **Projections**: DTO projections zamiast entity gdy nie potrzebujesz pełnego obiektu
6. **Second-level cache**: `@Cacheable` na entity, Ehcache/Caffeine jako provider
7. **Criteria API**: type-safe queries z `CriteriaBuilder`, `Specification<T>` w Spring Data
8. **Auditing**: `@CreatedDate`, `@LastModifiedDate`, `@CreatedBy` z Spring Data Auditing
9. **Transactions**: `@Transactional(readOnly = true)` dla read operations (optimization hint)
10. **Batch operations**: `spring.jpa.properties.hibernate.jdbc.batch_size=25` dla bulk inserts

## Przykłady

```java
// Entity with proper mapping
@Entity
@Table(name = "users")
public class User {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false, length = 100)
    private String name;

    @OneToMany(mappedBy = "user", fetch = FetchType.LAZY, cascade = CascadeType.ALL)
    private List<Order> orders = new ArrayList<>();

    // equals/hashCode on business key, not @Id
    @Override
    public boolean equals(Object o) {
        if (this == o) return true;
        if (!(o instanceof User other)) return false;
        return email != null && email.equals(other.email);
    }
}
```

```java
// N+1 prevention with JOIN FETCH
public interface UserRepository extends JpaRepository<User, Long> {
    @Query("SELECT u FROM User u JOIN FETCH u.orders WHERE u.id = :id")
    Optional<User> findByIdWithOrders(@Param("id") Long id);

    // Or with EntityGraph
    @EntityGraph(attributePaths = {"orders", "orders.items"})
    Optional<User> findWithOrdersById(Long id);
}
```

```java
// DTO projection (avoids loading full entity)
public interface UserSummary {
    String getName();
    String getEmail();
    Long getOrderCount();
}

@Query("SELECT u.name as name, u.email as email, COUNT(o) as orderCount " +
       "FROM User u LEFT JOIN u.orders o GROUP BY u.name, u.email")
List<UserSummary> findUserSummaries();
```

## Anty-wzorce
- `FetchType.EAGER` na `@OneToMany` (ładuje wszystkie relacje zawsze)
- Brak `JOIN FETCH` przy iterowaniu po kolekcji (N+1 queries)
- `equals()`/`hashCode()` na `@Id` (problemy z detached entities)
- Entity jako DTO (ujawnia wewnętrzną strukturę, ładuje niepotrzebne relacje)
- `CascadeType.ALL` bez przemyślenia (przypadkowe usunięcie powiązanych encji)
- Brak `@Transactional(readOnly = true)` na read operations
- Open Session in View (OSIV) enabled (lazy loading w kontrolerze = N+1)
