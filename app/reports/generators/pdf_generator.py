import logging
from io import BytesIO
from pathlib import Path
from textwrap import fill

from matplotlib.figure import Figure


def generate_pdf(transaction):
    fields = {
        "Дата (UTC)": transaction.created_at.strftime("%d.%m.%Y %H:%M"),
        "Тип": "Доход" if transaction.type == "income" else "Расход",
        "Название": transaction.title,
        "Категория": transaction.category,
        "Сумма": f"{transaction.amount:,.2f} руб.".replace(",", " "),
    }
    title = f"Квитанция № {transaction.id}"
    try:
        from jinja2 import Environment, FileSystemLoader
        from weasyprint import HTML

        templates = Path(__file__).parent.parent / "templates"
        env = Environment(loader=FileSystemLoader(templates), autoescape=True)
        html = env.get_template("invoice.html").render(title=title, fields=fields)
        return HTML(string=html).write_pdf()
    except Exception:
        logging.exception("Не удалось создать PDF из HTML, используется простая форма")

    figure = Figure(figsize=(8.27, 11.69))
    figure.text(0.1, 0.9, title, size=20)
    lines = [fill(f"{label}: {value}", width=48) for label, value in fields.items()]
    figure.text(0.1, 0.84, "\n\n".join(lines), va="top", size=12, parse_math=False)
    output = BytesIO()
    figure.savefig(output, format="pdf")
    return output.getvalue()
