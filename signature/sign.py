import hashlib
import hmac
import base64
from typing import Optional


def md5_sign(params: dict, secret: str, sign_key: str = 'sign') -> str:
    """
    MD5 签名（最常见，适用于微信支付 v2、大多数第三方通道）
    params: 请求参数字典
    secret: 密钥
    sign_key: 签名字段名（默认 'sign'，会从参与签名的字段中排除）
    """
    filtered = {k: v for k, v in params.items()
                if v is not None and v != '' and k != sign_key}
    sorted_str = '&'.join(f'{k}={v}' for k, v in sorted(filtered.items()))
    sign_str = sorted_str + f'&key={secret}'
    return hashlib.md5(sign_str.encode('utf-8')).hexdigest().upper()


def sha256_sign(params: dict, secret: str, sign_key: str = 'sign') -> str:
    """
    SHA256 签名（适用于微信支付 v3、部分新版通道）
    """
    filtered = {k: v for k, v in params.items()
                if v is not None and v != '' and k != sign_key}
    sorted_str = '&'.join(f'{k}={v}' for k, v in sorted(filtered.items()))
    sign_str = sorted_str + f'&key={secret}'
    return hashlib.sha256(sign_str.encode('utf-8')).hexdigest().upper()


def hmac_sha256_sign(message: str, secret: str) -> str:
    """
    HMAC-SHA256 签名（适用于部分跨境支付通道）
    """
    h = hmac.new(secret.encode('utf-8'), message.encode('utf-8'), hashlib.sha256)
    return base64.b64encode(h.digest()).decode('utf-8')


def verify_sign(params: dict, secret: str, received_sign: str,
               method: str = 'md5', sign_key: str = 'sign') -> bool:
    """
    验签
    method: 'md5' 或 'sha256'
    """
    if method == 'md5':
        expected = md5_sign(params, secret, sign_key)
    elif method == 'sha256':
        expected = sha256_sign(params, secret, sign_key)
    else:
        raise ValueError(f'Unsupported sign method: {method}')
    return hmac.compare_digest(expected, received_sign.upper())


if __name__ == '__main__':
    params = {
        'mch_id': '1234567',
        'out_trade_no': 'ORDER20260331001',
        'total_fee': '100',
        'nonce_str': 'abc123',
    }
    secret = 'your_secret_key'
    sign = md5_sign(params, secret)
    print(f'MD5 签名: {sign}')
    print(f'验签结果: {verify_sign(params, secret, sign)}')
