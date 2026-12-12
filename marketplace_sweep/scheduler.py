from __future__ import annotations

from . import infrai


def schedule_cleanup_sweep(task_url: str, cron_expr: str = "0 * * * *") -> str:
    data = infrai.cron.create(cron_expr=cron_expr, task=task_url)
    return str(data["job_id"])
