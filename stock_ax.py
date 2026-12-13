"""Read-only inventory transfer classroom demo; no ERP connection."""
import argparse
import csv
import json
from pathlib import Path

FLOOR = 2
BASE = Path(__file__).resolve().parent

def load(stores_path, routes_path):
    with Path(stores_path).open(encoding='utf-8-sig', newline='') as f:
        stores = [dict(store=r['store'].strip(), sku=r['sku'].strip(),
                       stock=int(r['stock']), sales7=int(r['sales7']),
                       unit_margin=int(r['unit_margin'])) for r in csv.DictReader(f)]
    routes = {}
    with Path(routes_path).open(encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f):
            k = (r['sender'].strip(), r['receiver'].strip())
            amount = int(r['cost_krw'])
            if k in routes or not all(k) or amount < 0:
                raise ValueError('이동비 행이 중복되거나 값이 잘못되었습니다.')
            routes[k] = amount
    index(stores)
    return stores, routes

def index(stores):
    if len(stores) < 2:
        raise ValueError('같은 상품의 매장 데이터가 2행 이상 필요합니다.')
    keys = ('stock', 'sales7', 'unit_margin')
    if any(not r.get('store') or not r.get('sku') or
           any(type(r.get(k)) is not int or r[k] < 0 for k in keys) for r in stores):
        raise ValueError('상품·매장 누락 또는 잘못된 숫자가 있습니다.')
    by_name = {r['store']:r for r in stores}
    if len(by_name) != len(stores) or len({r['sku'] for r in stores}) != 1:
        raise ValueError('한 번에 동일한 상품·색상·사이즈 1종과 매장별 1행만 허용합니다.')
    return by_name

def propose(stores):
    """Role 1: rank shortage and surplus; do not approve a move."""
    index(stores)
    need = sorted(stores, key=lambda r:(r['stock']-r['sales7'],r['store']))
    a=need[0]
    short=a['sales7']-a['stock']
    if short <= 0:
        return None
    donors=sorted((r for r in stores if r!=a),
                  key=lambda r:(-(r['stock']-r['sales7']-FLOOR),r['store']))
    c=donors[0]
    qty=min(short, c['stock']-c['sales7']-FLOOR)
    if qty<=0:
        return None
    return dict(sender=c['store'],receiver=a['store'],qty=qty,
                reason=f"받는 매장의 7일 예상 부족 {short}장 중 {qty}장 보충")

def review(proposal, stores, routes):
    """Role 2: recompute from original inputs, never trust proposal rationale."""
    by_name=index(stores)
    def hold(reason):
        return dict(status='보류', reason=reason)
    if not proposal:
        return hold('이동할 후보가 없거나 보낼 수 있는 재고가 없습니다.')
    a=by_name.get(proposal.get('receiver'))
    c=by_name.get(proposal.get('sender'))
    qty=proposal.get('qty')
    if not a or not c or a is c or type(qty) is not int or qty<=0:
        return hold('매장 또는 이동 수량이 잘못되었습니다.')
    after=c['stock']-qty
    if after < c['sales7']+FLOOR:
        return hold('보내는 매장에 최근 7일 판매량과 예비 2장을 남길 수 없습니다.')
    if qty>max(0,a['sales7']-a['stock']):
        return hold('받는 매장의 예상 부족 수량을 초과합니다.')
    cost=routes.get((c['store'],a['store']))
    if type(cost) is not int or cost < 0:
        return hold('해당 경로의 이동비가 확인되지 않습니다.')
    gain=qty*a['unit_margin']-cost
    result=dict(sender_after=after,sender_min=c['sales7']+FLOOR,
                receiver_after=a['stock']+qty,cost_krw=cost,gain_krw=gain)
    if gain<=0:
        return {**hold('가정한 판매 이익이 이동비를 넘지 않습니다.'),**result}
    return dict(status='승인 대기',reason='보내는 매장 잔량과 이동비 기준 통과. 담당자 결정 필요.',**result)

def run(stores,routes):
    p=propose(stores)
    return dict(sku=stores[0]['sku'],proposal=p,review=review(p,stores,routes),
                actual_transfer=False)

def render(r):
    p,q=r['proposal'],r['review']
    lines=['# 마운티아 AX 과제 시연: 재고 이동 추천표','',
           '> 가상 데이터 · 실제 재고 변경 없음 · 판매 효과는 가정','',
           f"**상품:** {r['sku']}　 **상태:** {q['status']}",'']
    if p:
        lines.extend([f"**제안:** {p['sender']}에서 {p['receiver']}으로 {p['qty']}장 이동",
                      f"**제안 근거:** {p['reason']}"])
    lines.append(f"**검토:** {q['reason']}")
    if 'cost_krw' in q:
        lines.extend(['',f"- 보내는 매장 이동 후 {q['sender_after']}장 (최소 {q['sender_min']}장)",
                      f"- 받는 매장 이동 후 {q['receiver_after']}장",
                      f"- 이동비 {q['cost_krw']:,}원 / 전량 추가 판매 가정 시 차감 후 {q['gain_krw']:,}원"])
    return '\n'.join(lines)+'\n'

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--stores',type=Path,default=BASE/'data/stores.csv')
    cli.add_argument('--routes',type=Path,default=BASE/'data/routes.csv')
    cli.add_argument('--json',action='store_true')
    args=cli.parse_args()
    try:
        result=run(*load(args.stores,args.routes))
    except (KeyError,ValueError,OSError) as e:
        cli.exit(2,f'입력 오류: {e}\n')
    print(json.dumps(result,ensure_ascii=False,indent=2) if args.json else render(result),end='\n' if args.json else '')

if __name__=='__main__':
    main()
