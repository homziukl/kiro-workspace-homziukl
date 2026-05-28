---
name: "Ruby Rails Patterns"
version: "1.0.0"
description: "Rails conventions, ActiveRecord, testing with RSpec, background jobs, and API-only mode"
tags:
  - ruby
  - rails
  - activerecord
  - rspec
  - sidekiq
---

# Ruby Rails Patterns

## Kiedy używać
Aktywuj ten skill gdy:
- Piszesz lub przeglądasz kod Ruby/Rails (`.rb`, `Gemfile`)
- Projektujesz modele ActiveRecord i migracje
- Piszesz testy z RSpec
- Implementujesz background jobs (Sidekiq, GoodJob)
- Budujesz API-only Rails application
- Konfigurujesz routing, middleware, concerns

## Instrukcje

### Rails Conventions (Convention over Configuration)
1. MVC: Models w `app/models/`, Controllers w `app/controllers/`, Views w `app/views/`
2. RESTful routes: `resources :users` generuje 7 standard actions (index, show, new, create, edit, update, destroy)
3. Naming: model singular PascalCase (`User`), table plural snake_case (`users`), controller plural (`UsersController`)
4. Fat models, skinny controllers — logika biznesowa w modelach lub service objects
5. Concerns dla shared behavior: `app/models/concerns/`, `app/controllers/concerns/`
6. Service objects w `app/services/` dla złożonej logiki wykraczającej poza model
7. Strong parameters: `params.require(:user).permit(:name, :email)` — nigdy mass assignment bez whitelisting

### ActiveRecord
1. Migrations: `rails generate migration AddEmailToUsers email:string:uniq`
2. Validations: `validates :email, presence: true, uniqueness: true, format: { with: URI::MailTo::EMAIL_REGEXP }`
3. Associations: `has_many`, `belongs_to`, `has_many :through` — zawsze z `dependent:` option
4. Scopes: `scope :active, -> { where(active: true) }` — chainable, reusable queries
5. Callbacks: `before_save`, `after_create` — używaj oszczędnie, preferuj service objects dla side effects
6. N+1 prevention: `includes(:association)`, `eager_load`, `preload` — użyj `bullet` gem do detekcji
7. Transactions: `ActiveRecord::Base.transaction { }` dla atomowych operacji
8. Query interface: preferuj `where`, `find_by`, `pluck` nad raw SQL

### RSpec Testing
1. Structure: `describe`, `context`, `it` — describe class/method, context scenario, it expectation
2. `let` / `let!` dla lazy/eager test data — preferuj `let` nad instance variables
3. FactoryBot: `create(:user)`, `build(:user)`, `build_stubbed(:user)` — preferuj `build` nad `create`
4. `subject` dla object under test: `subject { described_class.new(params) }`
5. Matchers: `expect(user).to be_valid`, `expect { action }.to change(User, :count).by(1)`
6. Request specs dla API testing: `get "/api/users"`, `expect(response).to have_http_status(:ok)`
7. Shared examples: `shared_examples "authenticatable"` — DRY test patterns
8. Database cleaner: `config.use_transactional_fixtures = true`

### Background Jobs
1. Sidekiq: `include Sidekiq::Job`, `perform_async(args)` — Redis-backed, concurrent
2. Job design: idempotent, small payload (IDs not objects), retry-safe
3. `sidekiq_options retry: 5, queue: 'critical'` — configure per job
4. ActiveJob adapter: `config.active_job.queue_adapter = :sidekiq` — framework-agnostic interface
5. Scheduled jobs: `sidekiq-cron` lub `whenever` gem
6. Error handling: `sidekiq_retries_exhausted` block dla dead letter handling
7. Testing: `Sidekiq::Testing.inline!` lub `have_enqueued_sidekiq_job` matcher

### API-Only Mode
1. `rails new app --api` — skip views, assets, cookies middleware
2. `ActionController::API` zamiast `ActionController::Base`
3. Serialization: `ActiveModelSerializers`, `Blueprinter`, lub `jbuilder`
4. Versioning: `namespace :v1` w routes, `Api::V1::UsersController`
5. Authentication: JWT (`devise-jwt`), API keys, OAuth2
6. Rate limiting: `rack-attack` gem
7. CORS: `rack-cors` gem z proper origin configuration
8. Pagination: `kaminari` lub `pagy` gem

## Przykłady

### Service object pattern
```ruby
class Users::CreateService
  def initialize(params:, current_user:)
    @params = params
    @current_user = current_user
  end

  def call
    user = User.new(@params)
    user.invited_by = @current_user

    ActiveRecord::Base.transaction do
      user.save!
      UserMailer.welcome(user).deliver_later
      AuditLog.record!(action: :user_created, actor: @current_user, target: user)
    end

    Result.success(user)
  rescue ActiveRecord::RecordInvalid => e
    Result.failure(e.record.errors)
  end
end
```

### RSpec request spec
```ruby
RSpec.describe "Users API", type: :request do
  describe "GET /api/v1/users" do
    let!(:users) { create_list(:user, 3) }

    it "returns paginated users" do
      get "/api/v1/users", headers: auth_headers
      expect(response).to have_http_status(:ok)
      expect(json_body["data"].size).to eq(3)
      expect(json_body["meta"]["total"]).to eq(3)
    end
  end
end
```

## Anty-wzorce

1. **Fat controllers**: logika biznesowa w kontrolerach — fix: extract do service objects / models
2. **N+1 queries**: iteracja po kolekcji z lazy-loaded associations — fix: `includes()`, `bullet` gem
3. **Callbacks hell**: łańcuch `after_save` callbacks z side effects — fix: explicit service objects
4. **Skip validations**: `save(validate: false)`, `update_column` — fix: zawsze waliduj, użyj migration dla data fixes
5. **Monolithic models**: model z 500+ linii — fix: concerns, service objects, value objects
6. **Raw SQL everywhere**: `User.where("email LIKE '%#{query}%'")` — SQL injection! fix: `User.where("email LIKE ?", "%#{query}%")`
7. **Testing implementation**: testowanie private methods — fix: testuj public interface, behavior not implementation
8. **Synchronous heavy work**: email sending, file processing w request cycle — fix: background jobs
