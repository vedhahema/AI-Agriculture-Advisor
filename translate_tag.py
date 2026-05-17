from django import template
from diagnosis.translation_service import translate

register = template.Library()

@register.simple_tag(takes_context=True)
def t(context, text):
    request = context.get('request')
    lang = 'English' # Default
    if request and hasattr(request, 'session'):
        lang = request.session.get('language', 'English')
    return translate(text, lang)
