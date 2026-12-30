"""Database setup — SQLite via SQLAlchemy."""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from sqlalchemy.pool import NullPool
import os

DEFAULT_DB = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "portfolio.db"))
DB_PATH = os.getenv("DB_PATH", DEFAULT_DB)
os.makedirs(os.path.dirname(DB_PATH) if os.path.dirname(DB_PATH) else ".", exist_ok=True)

engine = create_engine(
    f"sqlite:///{DB_PATH}",
    connect_args={"check_same_thread": False, "timeout": 30},
    poolclass=NullPool,
)

from sqlalchemy import event


@event.listens_for(engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA journal_mode = WAL")
    cursor.execute("PRAGMA busy_timeout = 10000")
    cursor.execute("PRAGMA synchronous = NORMAL")
    cursor.close()


SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    from app.models import Asset, Transaction, PriceCache, User, UserGoal  # noqa
    Base.metadata.create_all(bind=engine)
    _migrate_schema()
    _seed_default_users()
    _seed_default_goals()
    _seed_asier_data()


def _seed_default_goals():
    from app.models import UserGoal
    db = SessionLocal()
    try:
        for uid in ("asier", "demo"):
            existing = db.query(UserGoal).filter(UserGoal.user_id == uid).first()
            if not existing:
                db.add(UserGoal(
                    user_id=uid,
                    name="Patrimonio neto",
                    target_amount=100000.0,
                    target_date=None,
                ))
        db.commit()
    except Exception:
        db.rollback()
    finally:
        db.close()


def _migrate_schema():
    with engine.connect() as conn:
        try:
            columns = [c[1] for c in conn.exec_driver_sql("PRAGMA table_info(transactions)").fetchall()]
            if columns and "user_id" not in columns:
                conn.exec_driver_sql("ALTER TABLE transactions ADD COLUMN user_id VARCHAR(50) DEFAULT 'asier'")
        except Exception:
            pass
        try:
            conn.exec_driver_sql(
                "UPDATE users SET broker = 'Kutxabank / Scalable / Trade Republic' "
                "WHERE id = 'demo' AND broker IN ('MyInvestor / Indexa', 'Indexa / BBVA / Trade Republic')"
            )
            conn.commit()
        except Exception:
            pass


def _seed_default_users():
    from app.models import User
    db = SessionLocal()
    try:
        if db.query(User).count() == 0:
            demo_user = User(
                id="demo",
                name="Usuario Demo",
                email="demo@portfoliopro.app",
                password_hash=None,
                password_salt=None,
                strategy="Cartera Indexada Moderada",
                initial_balance=50000.0,
                broker="Kutxabank / Scalable / Trade Republic",
                avatar="DM",
                badge="Modo Demo",
                bg_gradient="linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%)",
                is_demo=True,
            )
            asier_user = User(
                id="asier",
                name="Asier Moreno",
                email="asier.moreno@portfoliopro.app",
                password_hash=None,
                password_salt=None,
                strategy="Cartera Indexada Global",
                initial_balance=100000.0,
                broker="MyInvestor",
                avatar="AM",
                badge="Cuenta Principal",
                bg_gradient="linear-gradient(135deg, #10b981 0%, #047857 100%)",
                is_demo=False,
            )
            db.add_all([demo_user, asier_user])
            db.commit()
    except Exception:
        db.rollback()
    finally:
        db.close()


def _seed_asier_data():
    """Ensure real portfolio assets, prices, and transactions exist on fresh deployment."""
    try:
        from app.models import Asset, Transaction, PriceCache
        from app.seed_data import ASSETS, PRICES, TRANSACTIONS

        db = SessionLocal()
        try:
            # 1. Seed assets
            seen_assets = {a.isin for a in db.query(Asset).all()}
            for a_data in ASSETS:
                if a_data["isin"] not in seen_assets:
                    db.add(Asset(**a_data))
                    seen_assets.add(a_data["isin"])
                else:
                    existing = db.query(Asset).filter(Asset.isin == a_data["isin"]).first()
                    if existing:
                        existing.name = a_data["name"]
                        if a_data.get("ticker"):
                            existing.ticker = a_data["ticker"]
                        if a_data.get("morningstar_id"):
                            existing.morningstar_id = a_data["morningstar_id"]
                        if a_data.get("category") and not existing.category:
                            existing.category = a_data["category"]

            # 2. Seed prices
            # Clean up any obsolete non-zero prices for TR_TRANSFER on persistent volumes
            db.query(PriceCache).filter(
                PriceCache.isin == "TR_TRANSFER",
            ).delete()

            # Purge any weekend dates from price_cache (funds do not liquidate on Saturdays or Sundays)
            try:
                from sqlalchemy import text
                db.execute(text("DELETE FROM price_cache WHERE strftime('%w', date) IN ('0', '6')"))
            except Exception:
                pass

            # Purge spurious 2026-11-30 mutual fund entries inserted by earlier seed or unfiltered comdirect gettex quotes
            SPURIOUS_FUND_ISINS_20261130 = (
                "IE0032126645",  # Vanguard U.S. 500 Index
                "LU0302296495",  # DNB Fund Technology
                "IE00BYX5NH74",  # Fidelity MSCI Japan Index
                "LU0261952682",  # Fidelity Euro 50 Index
                "IE000QAZP7L2",  # iShares Emerging Markets Index
                "IE00BKSBD942",  # Polar Capital Healthcare Opps
                "LU1372006947",  # Cobas Selection Fund
                "ES0146309002",  # Horos Value Internacional
                "ES0140794001",  # Gamma Global FI
            )
            db.query(PriceCache).filter(
                PriceCache.isin.in_(SPURIOUS_FUND_ISINS_20261130),
                PriceCache.date == "2026-11-30",
            ).delete(synchronize_session=False)

            # Purge unconverted USD prices previously saved from Finect for USD-denominated funds (IE00BKSBD942)
            db.query(PriceCache).filter(
                PriceCache.isin == "IE00BKSBD942",
                PriceCache.source == "live_finect",
                PriceCache.date <= "2026-12-08",
                PriceCache.price > 90.0,
            ).delete(synchronize_session=False)

            # Purge legacy fixed-purchase placeholders for Spanish Bond ES0000012411 (now valued live via LS Exchange Bid + accrued coupon)
            db.query(PriceCache).filter(
                PriceCache.isin == "ES0000012411",
                PriceCache.source == "purchase_fixed",
                PriceCache.date > "2026-10-26",
            ).delete(synchronize_session=False)

            # Purge shifted/duplicate 2026-12-18 Indexa EPSV entry (same NAV 23.305 as 2026-12-17)
            db.query(PriceCache).filter(
                PriceCache.isin == "0192#0011",
                PriceCache.date == "2026-12-18",
                PriceCache.price >= 23.30,
                PriceCache.price <= 23.31,
            ).delete(synchronize_session=False)

            # Purge any contaminated base-10000 BlackRock performanceData points for IE000QAZP7L2
            db.query(PriceCache).filter(
                PriceCache.isin == "IE000QAZP7L2",
                PriceCache.price > 50.0,
            ).delete(synchronize_session=False)

            for p_data in PRICES:
                entry = db.query(PriceCache).filter(
                    PriceCache.isin == p_data["isin"],
                    PriceCache.date == p_data["date"],
                ).first()
                if not entry:
                    src = "live_yahoo" if p_data["isin"] == "IE00B4ND3602" and p_data["date"] >= "2026-10-27" else ("history_sync" if p_data["isin"] == "IE00B4ND3602" else None)
                    row_data = dict(p_data)
                    if src:
                        row_data["source"] = src
                    db.add(PriceCache(**row_data))
                elif p_data.get("price") is not None and abs(entry.price - p_data["price"]) > 0.0001:
                    entry.price = p_data["price"]
                    if p_data["isin"] == "IE00B4ND3602":
                        entry.source = "live_yahoo" if p_data["date"] >= "2026-10-27" else "history_sync"

            # 3. Seed transactions — synchronize 'asier' transactions with TRANSACTIONS in seed_data.py
            def _tx_tuple(isin, dt, ttype, shares, price, amount, notes):
                return (
                    str(isin or ""),
                    str(dt or ""),
                    str(ttype or ""),
                    round(float(shares or 0), 4),
                    round(float(price or 0), 4),
                    round(float(amount or 0), 2),
                    str(notes or ""),
                )

            db_txs = db.query(Transaction).filter(Transaction.user_id == "asier").all()
            db_sigs = sorted(_tx_tuple(t.isin, t.date, t.type, t.shares, t.price, t.amount, t.notes) for t in db_txs)
            seed_sigs = sorted(
                _tx_tuple(t["isin"], t["date"], t["type"], t.get("shares"), t.get("price"), t.get("amount"), t.get("notes"))
                for t in TRANSACTIONS
            )
            if db_sigs != seed_sigs:
                db.query(Transaction).filter(Transaction.user_id == "asier").delete()
                for t_data in TRANSACTIONS:
                    db.add(Transaction(**t_data))

            db.commit()
        except Exception:
            db.rollback()
        finally:
            db.close()
    except ImportError:
        pass
