from django import template

register = template.Library()


@register.filter
def get_item(dictionary, key):
    """دریافت مقدار از دیکشنری با کلید"""
    if dictionary is None:
        return ''
    return dictionary.get(key, '')


@register.filter
def startswith(value, arg):
    """بررسی شروع رشته با مقدار مشخص"""
    return str(value).startswith(str(arg))


@register.filter
def split(value, arg):
    """تقسیم رشته با جداکننده"""
    return str(value).split(str(arg))


@register.filter
def floatformat(value, arg=0):
    """فرمت اعداد اعشاری"""
    try:
        return f"{float(value):.{int(arg)}f}"
    except (ValueError, TypeError):
        return value