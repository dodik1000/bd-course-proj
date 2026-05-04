from datetime import date, datetime


def fmt(value):
    if value is None:
        return ''
    if hasattr(value, 'strftime'):
        return value.strftime('%d.%m.%Y')
    return str(value)


def sql_date_from_ru(text):
    text = text.strip()
    if not text:
        return None
    for pattern in ('%d.%m.%Y', '%Y-%m-%d'):
        try:
            return datetime.strptime(text, pattern).strftime('%Y-%m-%d')
        except ValueError:
            pass
    raise ValueError('Дата должна быть в формате ДД.ММ.ГГГГ')
