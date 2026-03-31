from typing import List, Dict, Tuple


def reconcile(
    local_orders: List[Dict],
    channel_records: List[Dict],
    local_id_field: str = 'out_trade_no',
    channel_id_field: str = 'out_trade_no',
    amount_field: str = 'amount',
    tolerance: float = 0.01
) -> Dict:
    """
    自动对账核心函数
    local_orders:    本地订单列表
    channel_records: 通道对账记录列表
    返回: 对账结果，包含正常/差异/缺失订单
    """
    local_map = {str(o[local_id_field]): o for o in local_orders}
    channel_map = {str(r[channel_id_field]): r for r in channel_records}

    matched = []       # 金额一致
    mismatch = []      # 金额不一致
    local_only = []    # 本地有，通道无（漏单/撤单）
    channel_only = []  # 通道有，本地无（异常入账）

    for order_id, local in local_map.items():
        channel = channel_map.get(order_id)
        if not channel:
            local_only.append({'order_id': order_id, 'local': local})
        else:
            diff = abs(float(local[amount_field]) - float(channel[amount_field]))
            if diff <= tolerance:
                matched.append(order_id)
            else:
                mismatch.append({
                    'order_id': order_id,
                    'local_amount': local[amount_field],
                    'channel_amount': channel[amount_field],
                    'diff': round(diff, 2)
                })

    for order_id, record in channel_map.items():
        if order_id not in local_map:
            channel_only.append({'order_id': order_id, 'channel': record})

    return {
        'total_local': len(local_map),
        'total_channel': len(channel_map),
        'matched': len(matched),
        'mismatch': mismatch,
        'local_only': local_only,
        'channel_only': channel_only,
        'is_balanced': len(mismatch) == 0 and len(local_only) == 0 and len(channel_only) == 0
    }


if __name__ == '__main__':
    local = [
        {'out_trade_no': 'ORDER001', 'amount': '100.00'},
        {'out_trade_no': 'ORDER002', 'amount': '200.00'},
        {'out_trade_no': 'ORDER003', 'amount': '50.00'},
    ]
    channel = [
        {'out_trade_no': 'ORDER001', 'amount': '100.00'},
        {'out_trade_no': 'ORDER002', 'amount': '199.00'},  # 金额不符
        {'out_trade_no': 'ORDER004', 'amount': '80.00'},   # 本地无此单
    ]
    result = reconcile(local, channel)
    print(f'对账结果: {"平衡" if result["is_balanced"] else "存在差异"}')
    print(f'匹配: {result["matched"]} 笔')
    print(f'金额差异: {result["mismatch"]}')
    print(f'本地独有: {result["local_only"]}')
    print(f'通道独有: {result["channel_only"]}')
