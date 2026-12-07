# =====================================================================
#  [쓰레드 06] Queue — 생산자 · 소비자 패턴  (학생용)
# =====================================================================
#  📌 주문 접수(생산자 1명)가 큐에 넣고, 요리사(소비자 3명)가 꺼내서 처리
#
#  📚 작업 순서 : TODO 1 → 4
#  ▶ 실행 : python 06_queue_producer_consumer.py
#  ✅ 완성 기준 : 주문 9개 처리 · 약 0.9초 · 요리사 3명이 3개씩 나눠 처리
# =====================================================================
import queue
import threading
import time

orders: queue.Queue = queue.Queue()     # 내부에 Lock이 있어 여러 쓰레드가 안전하게 사용
done_log = []
log_lock = threading.Lock()


def cook() -> None:
    """소비자"""
    name = threading.current_thread().name
    while True:
        # TODO 1:
        #   ① order = orders.get()          ← 비어 있으면 들어올 때까지 기다림
        #   ② order가 None이면 (종료 신호) orders.task_done() 후 break
        #   ③ time.sleep(0.3)               ← 요리 시간
        #   ④ with log_lock: done_log.append((order, name))
        #   ⑤ print(f"  🍳 {name}: {order} 완료")
        #   ⑥ orders.task_done()            ← "하나 처리 끝" 알림 (빠뜨리면 join이 영원히 대기!)
        order = orders.get()   
        if order is None:
            orders.task_done()
            break
        time.sleep(0.3)
        with log_lock: done_log.append((order, name))
        print(f"  🍳 {name}: {order} 완료")
        orders.task_done()


def take_orders() -> None:
    """생산자"""
    # TODO 2: "주문1" ~ "주문9" 를 orders.put() 으로 넣고 접수 메시지 출력
    for i in range(1, 30):           # 1~9
        orders.put(f"주문{i}")       # 큐에 주문 넣기
        print(f"주문{i} 접수")


start = time.perf_counter()
# TODO 3: 요리사 쓰레드 3개 생성 (name="요리사1"~"요리사3") 후 start
chefs = []
# 나중에 join()으로 기다리거나 종료 신호 개수를 셀 때 쓰려고 쓰레드를 담아 두는 리스트
for i in range (1,4):
    t = threading.Thread(target=cook,name=f"요리사{i}")
    # target=cook : 함수 이름만 전달 (cook()처럼 괄호를 붙이면 메인에서 바로 실행돼 버림)
    # name        : cook() 안에서 threading.current_thread().name으로 "요리사1" 처럼 꺼내 씀
    t.start()
    # 시작하자마자 cook()의 orders.get()에서 주문이 들어올 때까지 대기
    # (요리사를 take_orders()보다 먼저 시작해야 주문이 들어오는 즉시 처리됨)
    chefs.append(t)
    # 리스트에 보관 → TODO 4에서 len(chefs)만큼 None 넣기 + 전원 join()

take_orders()
# TODO 4:
#   ① orders.join()                       ← 넣은 주문이 모두 task_done 될 때까지 대기
#   ② 요리사 수만큼 orders.put(None)       ← 종료 신호
#   ③ 모든 요리사 join()

print(f"\n  처리한 주문 {len(done_log)}개  ⏱ {time.perf_counter() - start:.2f}초")

orders.join()                        # 주문 9개가 전부 task_done 될 때까지 대기
# ① 큐의 "처리 중인 일" 카운터가 0이 될 때까지 메인이 기다림
#    (요리사가 task_done()을 부를 때마다 1씩 줄어듦 → 하나라도 빠뜨리면 여기서 영원히 대기)
for _ in chefs:
    # _ : 반복 횟수만 필요하고 값은 안 쓸 때 쓰는 관례적인 변수 이름
    orders.put(None)                 # 요리사 수(3)만큼 종료 신호
    # ② None = "퇴근하세요" 신호. 요리사 1명이 None을 1개 꺼내면 break로 종료
    #    → 요리사 수보다 적게 넣으면 못 받은 요리사는 get()에서 영원히 대기
for t in chefs:
    t.join()
    # ③ 요리사 쓰레드가 전부 끝날 때까지 기다림 (01의 for t in threads: t.join()과 같은 패턴)
# ---------------------------------------------------------------------
# 🤔 생각해 보기
#   1) ⑥ task_done()을 빠뜨리면 어떻게 될까? 종료 신호가 없어 프로그램이 종료가 되지 않는다.
#   2) 종료 신호(None)를 요리사 수보다 적게 넣으면? 
#       요리사 3명 중 "퇴근하세요" 쪽지를 못 받은 요리사가 생겨서, 프로그램이 영원히 끝나지 않는다 프로그램이 종료되지 않는다.
#       요리사3이 끝나길 기다리는데, 요리사3은 오지 않을 주문을 기다리고 있어서 프로그램이 멈춘 채로 안 끝납니다
#   3) FastAPI의 쓰레드 풀도 내부적으로 "일을 넣고 → 일꾼이 꺼내 가는" 구조다.
#      ThreadPoolExecutor와 이 예제의 공통점은? 
#       일꾼(쓰레드)을 미리 정해진 수만큼 만들어 두고, 일은 큐에 넣으면 일꾼이 하나씩 꺼내 처리합니다.
#       일이 일꾼보다 많으면 에러 없이 큐에서 순서대로 기다립니다. ThreadPoolExecutor, FastAPI가 모두 이 구조입니다.
# ---------------------------------------------------------------------
