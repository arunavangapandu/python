# Banking API

Production-ready Banking API built with FastAPI, Async SQLAlchemy, and PostgreSQL.

## Features

- **Authentication**: JWT based OAuth2 password flow.
- **Users**: User registration and management.
- **Accounts**: Create and list bank accounts.
- **Redis**: Balance caching + transaction idempotency (via `Idempotency-Key` header).
- **Transactions**: Deposit, Withdraw, and Transfer money between accounts (atomically).
- **Async**: Fully async database operations using `asyncpg`.
- **Validation**: Pydantic models for request/response validation.
- **Security**: Password hashing with Bcrypt.

## Setup

1. **Install Dependencies**

```bash
pip install -r requirements.txt
```

2. **Database + Redis Setup**

Ensure you have a PostgreSQL database running.
Ensure you have a Redis instance running.

Copy the example environment file:
```bash
cp example.env .env
```

Update `DATABASE_URL`, `SECRET_KEY`, and `REDIS_URL` in `.env`.
Default DB URL is: `postgresql+asyncpg://postgres:postgres@localhost:5432/banking_db`
Default Redis URL is: `redis://localhost:6379/0`

3. **Run Migrations**

```bash
alembic revision --autogenerate -m "Initial migration"
alembic upgrade head
```

4. **Run Application**

```bash
uvicorn app.main:app --reload
```

## API Documentation

Once running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API Endpoints

### Auth
- `POST /api/v1/login/access-token`: Login to get JWT token.

### Users
- `POST /api/v1/users/`: Register a new user.
- `GET /api/v1/users/me`: Get current user details.

### Accounts
- `POST /api/v1/accounts/`: Create a new account.
- `GET /api/v1/accounts/`: List your accounts.
- `GET /api/v1/accounts/{account_id}/balance`: Get account balance (cached).

### Transactions
- `POST /api/v1/transactions/deposit`: Deposit money.
- `POST /api/v1/transactions/withdraw`: Withdraw money.
- `POST /api/v1/transactions/transfer`: Transfer money to another account.
- `GET /api/v1/transactions/`: List transactions.

#### Idempotency
For `deposit`, `withdraw`, and `transfer`, you can pass an `Idempotency-Key` header to safely retry requests without creating duplicate transactions.
