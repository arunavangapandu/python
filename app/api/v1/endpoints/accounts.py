from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.api import deps
from app.core.config import settings
from app.models.account import Account
from app.models.user import User
from app.schemas.account import Account as AccountSchema, AccountBalance, AccountCreate

router = APIRouter()

@router.get("/{account_id}/balance", response_model=AccountBalance)
async def read_account_balance(
    account_id: int,
    db: AsyncSession = Depends(deps.get_db),
    redis: Redis = Depends(deps.get_redis),
    current_user: User = Depends(deps.get_current_active_user),
) -> Any:
    """
    Retrieve account balance (cached in Redis).
    """
    cache_key = f"acct:{account_id}:balance"
    cached = await redis.hgetall(cache_key)
    if cached and "balance" in cached and "currency" in cached:
        return AccountBalance(
            account_id=account_id,
            balance=float(cached["balance"]),
            currency=cached["currency"],
            cached=True,
        )

    result = await db.execute(select(Account).where(Account.id == account_id))
    account = result.scalars().first()
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    if not current_user.is_superuser and account.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    await redis.hset(
        cache_key,
        mapping={"balance": str(account.balance), "currency": account.currency},
    )
    await redis.expire(cache_key, settings.REDIS_BALANCE_TTL_SECONDS)

    return AccountBalance(
        account_id=account_id,
        balance=account.balance,
        currency=account.currency,
        cached=False,
    )


@router.get("/", response_model=List[AccountSchema])
async def read_accounts(
    db: AsyncSession = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(deps.get_current_active_user),
) -> Any:
    """
    Retrieve accounts.
    """
    # If superuser, can see all accounts. If not, only their own.
    if current_user.is_superuser:
        query = select(Account).offset(skip).limit(limit)
    else:
        query = select(Account).where(Account.owner_id == current_user.id).offset(skip).limit(limit)
        
    result = await db.execute(query)
    accounts = result.scalars().all()
    return accounts

@router.post("/", response_model=AccountSchema)
async def create_account(
    *,
    db: AsyncSession = Depends(deps.get_db),
    account_in: AccountCreate,
    current_user: User = Depends(deps.get_current_active_user),
) -> Any:
    """
    Create new account.
    """
    # Check if account number exists
    result = await db.execute(select(Account).where(Account.account_number == account_in.account_number))
    existing_account = result.scalars().first()
    if existing_account:
         raise HTTPException(
            status_code=400,
            detail="Account number already exists",
        )

    account = Account(
        account_number=account_in.account_number,
        currency=account_in.currency,
        owner_id=current_user.id,
        balance=0.0
    )
    db.add(account)
    await db.commit()
    await db.refresh(account)
    return account
