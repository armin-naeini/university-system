from django import template
import jdatetime
from datetime import datetime, date

register = template.Library()


@register.filter(name='jalali')
def jalali(value):
    if value is None:
        return '-'
    try:
        if isinstance(value, datetime):
            return jdatetime.datetime.fromgregorian(datetime=value).strftime('%Y/%m/%d %H:%M')
        if isinstance(value, date):
            return jdatetime.date.fromgregorian(date=value).strftime('%Y/%m/%d')
        return str(value)
    except:
        return str(value)