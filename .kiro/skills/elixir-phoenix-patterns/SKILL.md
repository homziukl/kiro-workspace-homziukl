---
name: "Elixir Phoenix Patterns"
version: "1.0.0"
description: "OTP, GenServer, LiveView, Ecto, and distributed systems patterns in Elixir/Phoenix"
tags:
  - elixir
  - phoenix
  - otp
  - liveview
  - ecto
---

# Elixir Phoenix Patterns

## Kiedy używać
Aktywuj ten skill gdy:
- Piszesz lub przeglądasz kod Elixir (`.ex`, `.exs`, `mix.exs`)
- Budujesz aplikację Phoenix (web, API, LiveView)
- Implementujesz OTP patterns (GenServer, Supervisor, Agent)
- Pracujesz z Ecto (schema, queries, migrations, changesets)
- Projektujesz distributed systems z Erlang/OTP
- Konfigurujesz real-time features z Phoenix Channels / LiveView

## Instrukcje

### OTP (Open Telecom Platform)
1. GenServer: stateful process — `init/1`, `handle_call/3` (sync), `handle_cast/2` (async), `handle_info/2` (messages)
2. Supervisor: monitors child processes, restarts on failure — `:one_for_one`, `:one_for_all`, `:rest_for_one`
3. Application: top-level supervisor tree — `mix.exs` → `application/0` → `mod: {MyApp.Application, []}`
4. Agent: simple state wrapper — `Agent.start_link`, `Agent.get`, `Agent.update`
5. Task: async computation — `Task.async/1`, `Task.await/1`, `Task.Supervisor` dla supervised tasks
6. Registry: process name registry — `Registry.start_link`, `{:via, Registry, {MyRegistry, key}}`
7. DynamicSupervisor: start children on demand — `DynamicSupervisor.start_child/2`
8. "Let it crash" philosophy: don't defensive-code everything, let supervisor restart

### GenServer Patterns
1. Client API: public functions that call GenServer — hide `GenServer.call/cast` from callers
2. State: use structs for complex state — `defstruct [:field1, :field2]`
3. Timeouts: `{:noreply, state, timeout}` — `handle_info(:timeout, state)` for idle cleanup
4. Hibernate: `{:noreply, state, :hibernate}` — reduce memory for idle processes
5. `handle_continue/2` — post-init work without blocking caller
6. Named processes: `name: __MODULE__` lub `{:via, Registry, ...}` — avoid atoms for dynamic names
7. Testing: start GenServer in test, send messages, assert state

### Phoenix Framework
1. Router: `scope "/api"`, `pipe_through :api`, `resources "/users", UserController`
2. Controllers: thin — delegate to context modules (business logic)
3. Contexts: bounded contexts — `Accounts.create_user(attrs)`, not `User.create(attrs)`
4. Plugs: composable middleware — `plug :authenticate` w controller, custom plugs w pipeline
5. JSON API: `Phoenix.Controller.json(conn, data)`, `Jason` encoder
6. Error handling: `ErrorView`, `FallbackController` dla consistent error responses
7. Telemetry: built-in telemetry events — `:telemetry.attach/4` dla metrics

### Phoenix LiveView
1. `mount/3` — initialize state (socket assigns)
2. `render/1` — HEEx template, reactive to assign changes
3. `handle_event/3` — client events (clicks, form submits)
4. `handle_info/2` — server-side messages (PubSub, process messages)
5. `assign/2`, `assign_new/3` — update socket state (triggers re-render)
6. LiveComponents: `live_component` — reusable, stateful UI components
7. Streams: `stream/3`, `stream_insert/3` — efficient large list rendering
8. `phx-` bindings: `phx-click`, `phx-submit`, `phx-change`, `phx-hook` (JS interop)
9. PubSub: `Phoenix.PubSub.broadcast/3` — real-time updates across LiveViews

### Ecto
1. Schema: `schema "users" do field :name, :string; timestamps() end`
2. Changesets: `cast(struct, params, [:name, :email]) |> validate_required([:name])` — validation pipeline
3. Queries: `from u in User, where: u.active == true, select: u` — composable query builder
4. Repo: `Repo.all/1`, `Repo.get!/2`, `Repo.insert/1` — database operations
5. Migrations: `mix ecto.gen.migration add_users` — versioned schema changes
6. Associations: `has_many`, `belongs_to`, `many_to_many` — preload z `Repo.preload/2`
7. Multi: `Ecto.Multi.new() |> Multi.insert(:user, changeset) |> Multi.run(:notify, fn ...)` — transactions
8. Embedded schemas: `embeds_one`, `embeds_many` — nested data without separate table

### Distributed Systems
1. Node connection: `Node.connect(:"node@host")` — Erlang distribution
2. `:global` registry: register processes across cluster
3. `libcluster` — automatic node discovery (Kubernetes, DNS, gossip)
4. Horde: distributed Supervisor and Registry — processes across nodes
5. Phoenix PubSub: `Phoenix.PubSub` z `pg2` adapter — cross-node messaging
6. Mnesia: distributed database built into OTP — for shared state
7. Consistent hashing: route requests to specific nodes — `:hash_ring`

## Przykłady

### GenServer with client API
```elixir
defmodule MyApp.Counter do
  use GenServer

  # Client API
  def start_link(initial \\\\ 0), do: GenServer.start_link(__MODULE__, initial, name: __MODULE__)
  def increment, do: GenServer.cast(__MODULE__, :increment)
  def get_count, do: GenServer.call(__MODULE__, :get)

  # Server callbacks
  @impl true
  def init(initial), do: {:ok, initial}

  @impl true
  def handle_cast(:increment, count), do: {:noreply, count + 1}

  @impl true
  def handle_call(:get, _from, count), do: {:reply, count, count}
end
```

### LiveView with PubSub
```elixir
defmodule MyAppWeb.DashboardLive do
  use MyAppWeb, :live_view

  @impl true
  def mount(_params, _session, socket) do
    if connected?(socket), do: Phoenix.PubSub.subscribe(MyApp.PubSub, "metrics")
    {:ok, assign(socket, metrics: Metrics.current())}
  end

  @impl true
  def handle_info({:metric_update, metrics}, socket) do
    {:noreply, assign(socket, metrics: metrics)}
  end

  @impl true
  def render(assigns) do
    ~H"""
    <div class="dashboard">
      <.metric_card :for={m <- @metrics} metric={m} />
    </div>
    """
  end
end
```

### Ecto Multi transaction
```elixir
def transfer_funds(from_id, to_id, amount) do
  Ecto.Multi.new()
  |> Ecto.Multi.run(:from_account, fn repo, _ ->
    case repo.get(Account, from_id) do
      nil -> {:error, :not_found}
      account -> {:ok, account}
    end
  end)
  |> Ecto.Multi.run(:debit, fn repo, %{from_account: account} ->
    changeset = Account.debit_changeset(account, amount)
    repo.update(changeset)
  end)
  |> Ecto.Multi.run(:credit, fn repo, _ ->
    account = repo.get!(Account, to_id)
    changeset = Account.credit_changeset(account, amount)
    repo.update(changeset)
  end)
  |> Repo.transaction()
end
```

## Anty-wzorce

1. **Synchronous GenServer calls for fire-and-forget**: `call` gdy `cast` wystarczy — fix: `cast` dla async, `call` tylko gdy potrzebujesz response
2. **God process**: jeden GenServer z ogromnym state i 20+ handlers — fix: decompose na mniejsze procesy
3. **Not using supervisors**: bare `GenServer.start_link` bez supervision tree — fix: zawsze pod Supervisor
4. **Fat controllers**: logika biznesowa w kontrolerach — fix: contexts (`Accounts.create_user/1`)
5. **N+1 w Ecto**: iteracja po kolekcji bez preload — fix: `Repo.preload(users, :posts)`, `from u in User, preload: [:posts]`
6. **Mutable assigns w LiveView**: modyfikowanie assign bez `assign/2` — fix: zawsze `assign(socket, key: value)`
7. **Atom creation from user input**: `String.to_atom(user_input)` — memory leak! fix: `String.to_existing_atom/1` lub keep as string
8. **Ignoring backpressure**: sending messages faster than process can handle — fix: `GenStage`, `Broadway`, flow control
