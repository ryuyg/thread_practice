# thread_practice

Python 스레드 프로그래밍 실습 저장소입니다. 다운로드 대기 시간 비교에서 시작해 공유 데이터 보호, 스레드 풀, 작업 큐를 익히고, FastAPI의 동시 요청 처리와 한정 수량 주문 처리에 적용합니다.

## 시작하기

아래 명령은 Python 3.12를 기준으로 작성했습니다. 01~06번과 08번은 Python 표준 라이브러리만 사용합니다.

```bash
git clone https://github.com/ryuyg/thread_practice.git
cd thread_practice
python student/01_thread_basic.py
```

01번은 각각 1초 동안 대기하는 모의 다운로드 세 건을 순차 실행과 스레드 실행으로 비교합니다. 순차 실행은 약 3초, 스레드 실행은 약 1초가 걸립니다. 02~06번과 08번은 위 명령의 파일명을 바꿔 실행합니다.

## 실습 목록

각 파일의 `TODO` 주석을 따라 코드를 읽거나 수정하고, 상단의 완성 기준과 실행 결과를 비교해 보세요.

| 번호 | 주제 | 확인할 내용 | 파일 |
| --- | --- | --- | --- |
| 01 | 스레드 기본 | `Thread`를 만들고 `start()`와 `join()`으로 시작과 종료 대기 | [`01_thread_basic.py`](student/01_thread_basic.py) |
| 02 | 인자, 결과, 데몬 스레드 | `args`와 `kwargs` 전달, 공유 딕셔너리에 결과 저장, `Thread` 상속, 데몬 설정에 따른 종료 동작 | [`02_args_result_daemon.py`](student/02_args_result_daemon.py) |
| 03 | 경쟁 상태와 `Lock` | 여러 스레드의 동시 출금에서 잔액 확인과 차감을 보호하는 방법 | [`03_race_condition_lock.py`](student/03_race_condition_lock.py) |
| 04 | GIL과 I/O·CPU 작업 | I/O 대기와 CPU 연산의 순차·스레드 실행 시간 측정, CPU 연산에 프로세스 풀 적용 | [`04_gil_cpu_vs_io.py`](student/04_gil_cpu_vs_io.py) |
| 05 | 스레드 풀 | `submit()`과 `Future.result()`, `as_completed()`의 완료 순서와 `map()`의 입력 순서, 작업 예외 처리 | [`05_threadpool_executor.py`](student/05_threadpool_executor.py) |
| 06 | 생산자·소비자 패턴 | `queue.Queue`로 주문을 전달하고 `task_done()`, `Queue.join()`, 종료 신호로 작업 마무리 | [`06_queue_producer_consumer.py`](student/06_queue_producer_consumer.py) |
| 07 | FastAPI와 이벤트 루프 | `def`와 `async def`에서 동기 대기와 비동기 대기가 동시 요청에 미치는 영향 | [서버](student/07_fastapi_threadpool/main.py) · [클라이언트](student/07_fastapi_threadpool/client.py) |
| 08 | 한정 수량 주문 처리 | 워커 최대 5개로 주문 20건을 처리하고, 재고 15개에 대한 `Lock` 적용 여부에 따라 결과 비교 | [`08_practice_order_system.py`](student/08_practice_order_system.py) |

### 실행할 때 참고할 점

- 02번은 `Counter`의 `join()`이 주석 처리되어 메인 스레드가 중간 합계를 출력할 수 있습니다. `heartbeat`는 `daemon=False`로 설정되어 메인 코드가 끝난 뒤에도 계속 실행됩니다. 실습을 마치려면 `Ctrl+C`를 누르세요.
- 03번은 14행에 `ㅔ` 한 글자가 있어 실행 즉시 `NameError`가 발생합니다. 해당 줄을 지운 뒤 출금 실습을 실행할 수 있습니다. 카운터 예제에서 `counter_lock`을 적용하는 코드는 주석에 남아 있습니다.
- 06번은 주문 29건을 큐에 넣고 요리사 스레드 3개로 처리합니다. `처리한 주문` 요약은 `orders.join()` 전에 출력되므로 출력 시점까지 완료된 건수만 표시합니다.
- 08번에서 `Lock`을 적용하면 성공 15건, 품절 5건, 남은 재고 0개가 나옵니다. `Lock` 없이 실행하면 여러 스레드가 같은 재고를 확인해 초과 판매가 발생할 수 있습니다.

## FastAPI 실습 실행하기

두 터미널에서 저장소 루트로 이동합니다. 터미널 1에서는 실습에 필요한 패키지를 설치하고 서버를 시작합니다.

```bash
python -m pip install fastapi uvicorn httpx
cd student/07_fastapi_threadpool
python -m uvicorn main:app
```

서버가 `http://127.0.0.1:8000`에서 시작되면 터미널 2에서 클라이언트를 실행합니다.

```bash
cd student/07_fastapi_threadpool
python client.py
```

클라이언트는 각 경로에 GET 요청 5개를 동시에 보내고, 전체 소요 시간과 요청을 처리한 스레드 이름을 출력합니다.

| 경로 | 대기 방식 | 요청 5개의 처리 결과 |
| --- | --- | --- |
| `/sync` | `def`에서 `time.sleep(1)` | 워커 스레드 5개에서 대기가 겹쳐 약 1초 |
| `/async-block` | `async def`에서 `time.sleep(1)` | 이벤트 루프가 멈춰 요청을 차례로 처리하므로 약 5초 |
| `/async-ok` | `async def`에서 `await asyncio.sleep(1)` | 메인 스레드의 이벤트 루프에서 대기가 겹쳐 약 1초 |

실제 측정 시간은 실행 환경에 따라 달라집니다. 실습이 끝나면 서버 터미널에서 `Ctrl+C`로 종료합니다.
