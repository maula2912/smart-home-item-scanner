import calendar
from datetime import date

def add_months(source_date, months):
    """Menambahkan bulan dan menangani akhir bulan, misalnya 31 Januari + 1 bulan."""
    month_index = source_date.month - 1 + months
    year = source_date.year + month_index // 12
    month = month_index % 12 + 1
    day = min(source_date.day, calendar.monthrange(year, month)[1])
    return date(year, month, day)

def days_remaining(due_date, today=None):
    if today is None:
        today = date.today()
    return (due_date - today).days

def status_for_days(days):
    if days < 0:
        return "Melewati tanggal acuan", "red"
    if days == 0:
        return "Tanggal acuan hari ini", "red"
    if days <= 7:
        return "Segera periksa", "orange"
    if days <= 30:
        return "Mendekati", "yellow"
    return "Masih lebih dari 30 hari", "green"
