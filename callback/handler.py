import hashlib
from functools import wraps
from typing import Callable, Optional

# 简单内存幂等存储（生产环境建议换成 Redis）
_processed_orders = set()


def idempotent_callback(get_order_id: Callable):
    """
    幂等回调装饰器
    get_order_id: 从回调数据中提取订单号的函数
    用法：
        @idempotent_callback(lambda data: data['out_trade_no'])
        def handle_callback(data):
            ...
    """
    def decorator(func):
        @wraps(func)
        def wrapper(data, *args, **kwargs):
            order_id = get_order_id(data)
            if order_id in _processed_orders:
                return {'code': 'SUCCESS', 'msg': '已处理，忽略重复回调'}
            result = func(data, *args, **kwargs)
            _processed_orders.add(order_id)
            return result
        return wrapper
    return decorator


def parse_callback(raw_data: dict, required_fields: list) -> tuple[bool, str, dict]:
    """
    回调数据基础校验
    返回: (is_valid, error_msg, parsed_data)
    """
    missing = [f for f in required_fields if f not in raw_data or not raw_data[f]]
    if missing:
        return False, f'缺少必要字段: {missing}', {}
    return True, '', raw_data


def make_success_response(channel: str = 'default') -> str:
    """
    生成回调成功响应（不同通道格式不同）
    """
    responses = {
        'wechat': 'SUCCESS',
        'alipay': 'success',
        'default': 'SUCCESS',
    }
    return responses.get(channel, 'SUCCESS')


# 示例用法
if __name__ == '__main__':
    REQUIRED_FIELDS = ['out_trade_no', 'trade_status', 'total_amount']

    @idempotent_callback(lambda data: data['out_trade_no'])
    def handle_payment_callback(data: dict) -> dict:
        is_valid, err, parsed = parse_callback(data, REQUIRED_FIELDS)
        if not is_valid:
            return {'code': 'FAIL', 'msg': err}
        # 更新订单状态逻辑
        print(f'处理订单: {parsed["out_trade_no"]} 状态: {parsed["trade_status"]}')
        return {'code': 'SUCCESS'}

    # 模拟两次相同回调
    callback_data = {'out_trade_no': 'ORDER001', 'trade_status': 'TRADE_SUCCESS', 'total_amount': '100'}
    print(handle_payment_callback(callback_data))
    print(handle_payment_callback(callback_data))  # 第二次应被幂等拦截
