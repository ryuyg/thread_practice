# =====================================================================
#  [쓰레드 08] 종합 과제 — 한정 수량 주문 처리 시스템  (학생용)
# =====================================================================
#  📝 상황
#    한정판 상품 재고 15개. 주문 20건이 동시에 들어온다.
#    주문 1건 처리(결제 확인)에는 0.1~0.3초가 걸린다.
#
#  📝 요구사항
#    1) ThreadPoolExecutor(max_workers=5)로 20건을 동시에 처리
#    2) 재고 확인 → 차감은 Lock으로 보호 (재고가 음수가 되면 안 됨)
#    3) 각 주문의 결과 (주문번호, "성공"/"품절", 쓰레드이름)를 return 하고
#       as_completed로 모아서 출력
#    4) 성공 수 · 품절 수 · 남은 재고 · 걸린 시간 출력
#    5) use_lock=False 로도 실행해 결과 비교
#    6) (도전) 정확하면서 더 빠르게 만들기 — Lock 안에 무엇을 넣고 무엇을 뺄까?
#
#  ▶ 실행 : python 08_practice_order_system.py
#  ✅ 완성 기준
#     Lock 사용 : 성공 15 · 품절 5 · 남은 재고 0
#     Lock 없음 : 성공이 15보다 많고 재고가 음수
# =====================================================================
import random
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed


class Store:
    """한정 수량 상품을 파는 가게. 여러 쓰레드가 동시에 stock을 건드린다."""

    def __init__(self, stock: int):
        self.stock = stock                 # 남은 재고 (쓰레드들이 공유하는 값)
        self.lock = threading.Lock()       # 재고 확인~차감을 한 번에 한 쓰레드만 하도록 막는 자물쇠

    def order(self, order_id: int, delay: float, use_lock: bool = True) -> tuple:
        # 주문 1건 처리 진입점. use_lock에 따라 Lock 보호 여부를 선택한다.
        # TODO 1: use_lock이 True면 with self.lock: 안에서, 아니면 그냥 self._process(...) 호출
        if use_lock:
            with self.lock:
                return self._process(order_id, delay)
        return self._process(order_id, delay)   # Lock 없이 실행 (비교용)

    def _process(self, order_id: int, delay: float) -> tuple:
        # 실제 주문 로직. 확인(check)과 차감(act) 사이에 sleep이 있어서
        # Lock이 없으면 여러 쓰레드가 같은 재고를 보고 동시에 통과한다 (race condition).
        # TODO 2: ① 재고 확인 → ② time.sleep(delay) → ③ 재고 -1 → (order_id, "성공", 쓰레드이름)
        #         재고가 없으면 (order_id, "품절", 쓰레드이름)
        if self.stock > 0:                 # ① 재고 확인
            time.sleep(delay)              # ② 결제 확인 시간
            self.stock -= 1                # ③ 재고 차감
            return order_id, "성공", threading.current_thread().name
        return order_id, "품절", threading.current_thread().name

def run(use_lock: bool) -> None:
    # 주문 20건을 쓰레드풀로 처리하고 결과를 집계해 출력한다.
    random.seed(42)                      # 매번 같은 결과가 나오도록 고정 (지우지 마세요)
    delays = [random.uniform(0.1, 0.3) for _ in range(20)]   # 주문별 결제 확인 시간 (0.1~0.3초)
    store = Store(15)                                        # 재고 15개로 시작

    start = time.perf_counter()
    # TODO 3: ThreadPoolExecutor(max_workers=5)로 주문 1~20을 submit
    #   executor.submit(store.order, i, delays[i - 1], use_lock)
    #   as_completed로 결과를 모아 results 리스트에 저장
    with ThreadPoolExecutor(max_workers=5, thread_name_prefix="order") as executor:
        # 주문 1~20번을 풀에 제출 (동시에 최대 5개만 실행, 나머지는 대기)
        futures = [executor.submit(store.order, i, delays[i - 1], use_lock) for i in range(1, 21)]
        # 끝나는 순서대로 결과를 꺼냄 (제출 순서와 다를 수 있음)
        results = [f.result() for f in as_completed(futures)]
    sec = time.perf_counter() - start

    # TODO 4: 성공 수 · 품절 수 · 남은 재고(store.stock) · 걸린 시간(sec) 출력
    ok = [r for r in results if r[1] == "성공"]        # r = (주문번호, 결과, 쓰레드이름)
    sold_out = [r for r in results if r[1] == "품절"]
    print(f"  성공 {len(ok)}건 · 품절 {len(sold_out)}건 · 남은 재고 {store.stock}개 · ⏱ {sec:.2f}초")
    print(f"  품절된 주문 번호: {sorted(r[0] for r in sold_out)}\n")

# 같은 조건으로 Lock 사용/미사용을 각각 실행해 결과를 비교한다.
print("[1] Lock 사용")
run(use_lock=True)

print("[2] Lock 없음 (비교용)")
run(use_lock=False)

# TODO 5 (도전): 정확하면서 더 빠른 버전 만들기
#   힌트: 오래 걸리는 time.sleep(결제 확인)까지 Lock 안에 있으면 사실상 한 명씩 처리된다.
#        Lock 안에서는 "재고 확인 + 차감(예약)"만 하고, 결제 확인은 Lock 밖에서 하면?
