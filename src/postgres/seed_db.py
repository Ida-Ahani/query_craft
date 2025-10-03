import asyncio
import random
from typing import List

import sqlalchemy as sa
from faker import Faker
from faker_commerce import Provider as CommerceProvider

from src.utils.console_logger import log_info, log_error
from src.postgres.models import Base, Customer, Product, Order
from src.postgres.postgres_datasource import PostgresDataSource


fake = Faker()
fake.add_provider(CommerceProvider)


class SeedDB:
    def __init__(self, ds: PostgresDataSource = PostgresDataSource()) -> None:
        self.ds = ds

    async def _has_data(self, table) -> bool:
        """Check if a table already has rows"""
        count_stmt = sa.select(sa.func.count())
        result = await self.ds.fetch_one(count_stmt.select_from(table))
        count = list(result.values())[0] if result else 0
        return count > 0

    async def seed_customers(self, n: int = 1000) -> None:
        table = Customer.__table__
        if await self._has_data(table):
            log_info("✅ Customers already exist, skipping seeding")
            return

        rows: List[dict] = [
            {
                "name": fake.name(),
                "email": fake.unique.email(),
                "registration_date": fake.date_between(
                    start_date="-2y", end_date="today"
                ),
            }
            for _ in range(n)
        ]
        await self.ds.insert_many(table, rows)
        log_info(f"🌱 Seeded {n} customers")

    async def seed_products(self, n: int = 2000) -> None:
        table = Product.__table__
        if await self._has_data(table):
            log_info("✅ Products already exist, skipping seeding")
            return

        rows: List[dict] = [
            {
                "name": fake.ecommerce_name(),
                "category": fake.ecommerce_category(),
                "price": round(random.uniform(5, 50000), 2),
            }
            for _ in range(n)
        ]
        await self.ds.insert_many(table, rows)
        log_info(f"🌱 Seeded {n} products")

    async def seed_orders(self, n: int = 2000) -> None:
        table = Order.__table__
        if await self._has_data(table):
            log_info("✅ Orders already exist, skipping seeding")
            return

        customers = await self.ds.fetch_all(sa.select(Customer.__table__.c.id))
        products = await self.ds.fetch_all(sa.select(Product.__table__.c.id))
        customer_ids = [c["id"] for c in customers]
        product_ids = [p["id"] for p in products]
        if not customer_ids or not product_ids:
            log_info("⚠️ Skipping orders seeding: missing customers/products")
            return

        rows: List[dict] = [
            {
                "customer_id": random.choice(customer_ids),
                "product_id": random.choice(product_ids),
                "order_date": fake.date_between(start_date="-1y", end_date="today"),
                "quantity": random.randint(1, 5),
                "status": random.choice(
                    ["pending", "processing", "shipped", "delivered", "cancelled"]
                ),
            }
            for _ in range(n)
        ]
        await self.ds.insert_many(table, rows)
        log_info(f"🌱 Seeded {n} orders")

    async def setup(self) -> None:
        """Create tables if missing and seed all data"""
        async with self.ds.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

        await self.seed_customers()
        await self.seed_products()
        await self.seed_orders()
        log_info("✅ Database setup complete")
