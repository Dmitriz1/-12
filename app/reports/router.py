from datetime import date

from fastapi import APIRouter, Depends, Query, Response
from fastapi.responses import StreamingResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.concurrency import run_in_threadpool

from app.database import get_db
from app.exceptions.custom_exceptions import UnauthorizedError
from app.reports.generators.export import generate_csv, generate_excel
from app.reports.schemas import CategoryRow, DashboardSummary, Period
from app.reports.services.analytics_service import AnalyticsService
from app.reports.services.dashboard_service import DashboardService
from app.reports.services.document_service import DocumentService
from app.routers.auth import auth_required
from app.schemas.transaction import TransactionType


async def report_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(HTTPBearer(auto_error=False)),
    db: AsyncSession = Depends(get_db),
):
    if not credentials:
        raise UnauthorizedError("Требуется авторизация")
    return await auth_required(f"Bearer {credentials.credentials}", db)


router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/dashboard/kpi", response_model=DashboardSummary)
async def kpi(
    period: Period = "month",
    service: DashboardService = Depends(),
    user_id: int = Depends(report_user),
):
    return await service.get_kpi_summary(user_id, period)


@router.get("/dashboard/sales-chart", summary="Динамика доходов и расходов")
async def sales_chart(
    period: Period = "month",
    service: DashboardService = Depends(),
    user_id: int = Depends(report_user),
):
    return await service.get_sales_chart_data(user_id, period)


@router.get("/dashboard/top-products", summary="Крупнейшие категории расходов")
async def top_products(
    period: Period = "month",
    limit: int = Query(10, ge=1, le=50),
    service: DashboardService = Depends(),
    user_id: int = Depends(report_user),
):
    return await service.get_top_products(user_id, period, limit)


async def category_report(
    date_from: date,
    date_to: date,
    type: TransactionType = "expense",
    service: AnalyticsService = Depends(),
    user_id: int = Depends(report_user),
):
    return await service.sales_by_category(user_id, date_from=date_from, date_to=date_to, type=type)


@router.get("/analytics/sales-by-category", response_model=list[CategoryRow])
async def sales_by_category(rows: list = Depends(category_report)):
    return rows


@router.get("/analytics/sales-by-category/csv", response_class=StreamingResponse)
async def export_csv(rows: list = Depends(category_report)):
    return StreamingResponse(
        generate_csv(rows),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=categories.csv"},
    )


@router.get("/analytics/sales-by-category/excel", response_class=Response)
async def export_excel(rows: list = Depends(category_report)):
    return Response(
        await run_in_threadpool(generate_excel, rows),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=categories.xlsx"},
    )


@router.get("/documents/invoice/{order_id}/pdf", response_class=Response, summary="Квитанция по транзакции")
async def invoice(
    order_id: int,
    service: DocumentService = Depends(),
    user_id: int = Depends(report_user),
):
    return Response(
        await service.generate_invoice_pdf(user_id, order_id),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=invoice_{order_id}.pdf"},
    )
