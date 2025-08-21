from fastapi import APIRouter, Depends, Request, Form
from fastapi.responses import RedirectResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from . import models, database

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Helper: get logged-in user
def get_current_user(request: Request, db: Session):
    user_id = request.cookies.get("user_id")
    if not user_id:
        return None
    return db.query(models.User).filter(models.User.id == int(user_id)).first()

# Helper: ensure account belongs to logged-in user
def verify_account_owner(account_id: int, user_id: int, db: Session):
    account = db.query(models.Account).filter(models.Account.id == account_id).first()
    if not account or account.user_id != user_id:
        return None
    return account

# ---------------- ROUTES ----------------

@router.get("/accounts", response_class=HTMLResponse)
def view_accounts(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse(url="/login")

    return templates.TemplateResponse("accounts.html", {"request": request, "user": user, "accounts": user.accounts})

@router.post("/accounts/create")
def create_account(request: Request, account_type: str = Form(...), db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse(url="/login")

    new_account = models.Account(account_type=account_type, balance=0.0, owner=user)
    db.add(new_account)
    db.commit()
    return RedirectResponse(url="/accounts", status_code=303)

@router.post("/accounts/deposit/{account_id}")
def deposit(request: Request, account_id: int, amount: float = Form(...), db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse(url="/login")

    account = verify_account_owner(account_id, user.id, db)
    if not account:
        return {"error": "Unauthorized or account not found"}

    account.balance += amount
    txn = models.Transaction(txn_type="deposit", amount=amount, account=account)
    db.add(txn)
    db.commit()
    return RedirectResponse(url="/accounts", status_code=303)

@router.post("/accounts/withdraw/{account_id}")
def withdraw(request: Request, account_id: int, amount: float = Form(...), db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse(url="/login")

    account = verify_account_owner(account_id, user.id, db)
    if not account:
        return {"error": "Unauthorized or account not found"}
    if account.balance < amount:
        return {"error": "Insufficient balance"}

    account.balance -= amount
    txn = models.Transaction(txn_type="withdraw", amount=amount, account=account)
    db.add(txn)
    db.commit()
    return RedirectResponse(url="/accounts", status_code=303)

@router.post("/accounts/transfer")
def transfer(request: Request, from_account: int = Form(...), to_account: int = Form(...), amount: float = Form(...), db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse(url="/login")

    acc_from = verify_account_owner(from_account, user.id, db)
    acc_to = db.query(models.Account).filter(models.Account.id == to_account).first()

    if not acc_from:
        return {"error": "Unauthorized source account"}
    if not acc_to:
        return {"error": "Destination account not found"}
    if acc_from.balance < amount:
        return {"error": "Insufficient balance"}

    # transfer
    acc_from.balance -= amount
    txn_out = models.Transaction(txn_type="transfer", amount=amount, account=acc_from, related_account=to_account)
    db.add(txn_out)

    acc_to.balance += amount
    txn_in = models.Transaction(txn_type="transfer", amount=amount, account=acc_to, related_account=from_account)
    db.add(txn_in)

    db.commit()
    return RedirectResponse(url="/accounts", status_code=303)

@router.get("/transactions/{account_id}", response_class=HTMLResponse)
def view_transactions(account_id: int, request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse(url="/login")

    account = verify_account_owner(account_id, user.id, db)
    if not account:
        return {"error": "Unauthorized or account not found"}

    return templates.TemplateResponse("transactions.html", {"request": request, "account": account, "transactions": account.transactions})