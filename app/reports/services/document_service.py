from fastapi import Depends
from starlette.concurrency import run_in_threadpool

from app.exceptions.custom_exceptions import NotFoundError
from app.reports.generators.pdf_generator import generate_pdf
from app.repositories.transactionrepo import TransactionRepository


class DocumentService:
    def __init__(self, repo: TransactionRepository = Depends()):
        self.repo = repo

    async def generate_invoice_pdf(self, user_id: int, order_id: int):
        transaction = await self.repo.get_by_id(order_id, user_id)
        if transaction is None:
            raise NotFoundError("Transaction", order_id)
        return await run_in_threadpool(generate_pdf, transaction)
