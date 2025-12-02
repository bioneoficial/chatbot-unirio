"""
Telegram Interface - Formatação de Mensagens
Baseado na interface do WhatsApp, adaptável para Markdown/HTML do Telegram
"""

from interface_whatsapp import FormatadorWhatsApp


class FormatadorTelegram(FormatadorWhatsApp):
    """Formata mensagens para interface do Telegram.

    Inicialmente herda todo o comportamento do FormatadorWhatsApp.
    Futuras adaptações específicas (Markdown/HTML) podem ser feitas
    sobrescrevendo métodos conforme necessário.
    """

    # Exemplo de ponto de extensão futuro:
    # def formatar_saudacao(self) -> str:
    #     base = super().formatar_saudacao()
    #     return base
