from server.config import settings
from server.utils.smtp import send_email


async def test_html_email(smtp):
    await send_email("to@example.com", "Тема", "<b>Привет</b>")
    smtp.assert_awaited_once()
    (message,) = smtp.await_args.args
    assert message["From"] == settings.SMTP_LOGIN
    assert message["To"] == "to@example.com"
    assert message["Subject"] == "Тема"
    (part,) = message.get_payload()
    assert part.get_content_type() == "text/html"
    assert part.get_payload(decode=True).decode() == "<b>Привет</b>"
    assert smtp.await_args.kwargs["start_tls"] is True
