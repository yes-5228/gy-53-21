from datetime import datetime
import random
import time


def generate_invoice_no(order_id):
    stamp = datetime.now().strftime("%Y%m%d%H%M%S")
    return f"INV{stamp}{order_id:04d}"


def send_invoice_email(invoice, to_email):
    """模拟发送电子发票邮件。返回 (success, message) 元组。"""
    if not to_email or "@" not in to_email:
        return False, "邮箱地址无效"

    time.sleep(0.3)

    success = random.random() > 0.1
    if success:
        return True, f"电子发票已发送至 {to_email}"
    else:
        return False, "邮件发送失败，请稍后重试"
