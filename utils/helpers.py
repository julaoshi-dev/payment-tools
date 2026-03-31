import time
import uuid
from datetime import datetime
from zoneinfo import ZoneInfo


def yuan_to_fen(yuan: float) -> int:
    """元转分（避免浮点精度问题）"""
    return int(round(yuan * 100))


def fen_to_yuan(fen: int) -> str:
    """分转元，保留两位小数"""
    return f'{fen / 100:.2f}'


def gen_nonce_str(length: int = 16) -> str:
    """生成随机字符串（用于签名防重放）"""
    return uuid.uuid4().hex[:length]


def gen_out_trade_no(prefix: str = 'ORD') -> str:
    """生成唯一订单号"""
    ts = datetime.now().strftime('%Y%m%d%H%M%S')
    rand = uuid.uuid4().hex[:6].upper()
    return f'{prefix}{ts}{rand}'


def now_timestamp(tz: str = 'Asia/Shanghai') -> int:
    """获取当前时间戳（秒）"""
    return int(datetime.now(ZoneInfo(tz)).timestamp())


def format_amount(amount, unit: str = 'yuan') -> str:
    """
    格式化金额显示
    unit: 'yuan'（元）或 'fen'（分）
    """
    if unit == 'fen':
        return f'¥{fen_to_yuan(int(amount))}'
    return f'¥{float(amount):.2f}'


def mask_sensitive(value: str, keep_start: int = 3, keep_end: int = 4) -> str:
    """脱敏处理（适用于银行卡号、手机号等）"""
    if len(value) <= keep_start + keep_end:
        return value
    masked_len = len(value) - keep_start - keep_end
    return value[:keep_start] + '*' * masked_len + value[-keep_end:]


if __name__ == '__main__':
    print(yuan_to_fen(99.99))          # 9999
    print(fen_to_yuan(9999))           # 99.99
    print(gen_nonce_str())             # 随机16位
    print(gen_out_trade_no())          # ORD20260331XXXXXX
    print(format_amount(9999, 'fen'))  # ¥99.99
    print(mask_sensitive('6222021234567890'))  # 622**********7890
