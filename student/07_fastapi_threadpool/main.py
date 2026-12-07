# =====================================================================
#  [쓰레드 07] FastAPI와 쓰레드 — def vs async def  (학생용)
# =====================================================================
#  ▶ 실행 순서
#    터미널 1 :  uvicorn main:app          (이 폴더에서)
#    터미널 2 :  python client.py          (완성본 제공 — 동시 요청 5개씩)
#
#  📚 작업 순서 : TODO 1 → 3
#  ✅ 완성 기준 (요청 5개 동시)
#    /sync          약 1~1.6초 · 서로 다른 워커 쓰레드 5개
#    /async-block   약 5~5.5초 · MainThread 1개
#    /async-ok      약 1~1.5초 · MainThread 1개
# =====================================================================
import asyncio
import threading
import time

from fastapi import FastAPI

app = FastAPI(title="쓰레드 실습 07")


def thread_name() -> str:
    """(완성본 제공) 워커 쓰레드는 이름이 같아서 ID 끝자리를 붙여 구분"""
    t = threading.current_thread()
    return f"{t.name} #{t.ident % 10000}"


# TODO 1: GET /sync — def 함수
#   time.sleep(1) 후 {"type": "def + time.sleep", "thread": thread_name()} 반환
@app.get("/sync")
def sync_endpoint():
    # def → FastAPI가 워커 쓰레드(풀)에서 실행 → 5개 동시 요청도 서로 다른 쓰레드가 처리
    # (요청마다 풀의 일꾼이 하나씩 맡음 → 06의 "큐 + 요리사"와 같은 구조)
    time.sleep(1)
    # 동기 대기라 이 일꾼은 1초 동안 멈추지만, 다른 일꾼들이 따로 있어서 다른 요청은 영향 없음
    return {"type": "def + time.sleep", "thread": thread_name()}
    # 결과: 5개 동시 요청 → 약 1초 / 쓰레드 이름이 서로 다름 (AnyIO worker thread)

# TODO 2: GET /async-block — async def 함수
#   time.sleep(1) 후 {"type": "async def + time.sleep", "thread": thread_name()} 반환
#   ※ 일부러 잘못된 코드를 만들어 보는 것! (await 없는 동기 대기)
@app.get("/async-block")
async def asyncblock():
    # async def → 워커 쓰레드가 아니라 메인 쓰레드의 이벤트 루프에서 직접 실행
    time.sleep(1)
    # ⚠️ await 없는 동기 대기 → 이벤트 루프(일꾼 1명)가 1초 동안 통째로 멈춤
    #    그동안 다른 요청은 아무것도 처리 못 하고 줄 서서 기다림 (/async-ok도 같이 느려짐)
    return {"type": "async def + time.sleep", "thread": thread_name()}
    # 결과: 5개 동시 요청 → 약 5초(1초 × 5, 차례로 처리) / 쓰레드는 MainThread 1개

# TODO 3: GET /async-ok — async def 함수
#   await asyncio.sleep(1) 후 {"type": "async def + await asyncio.sleep", "thread": thread_name()} 반환
@app.get("/async-ok")
async def asyncok():
    # 같은 async def + 같은 MainThread 이지만 대기 방식이 다름
    await asyncio.sleep(1)
    # await = "나 1초 기다릴 테니 그동안 다른 요청 먼저 처리해" 하고 이벤트 루프에 양보
    #        → 5개 요청이 동시에 대기 상태로 들어감
    return {"type": "async def + await asyncio.sleep", "thread": thread_name()}
    # 결과: 5개 동시 요청 → 약 1초 / 쓰레드는 MainThread 1개 (쓰레드 하나로도 동시 처리 가능)

# ---------------------------------------------------------------------
# 🤔 생각해 보기
#   1) /async-block 이 5초 걸리는 동안 브라우저로 /async-ok 에 접속하면? 
        # /async-ok도 같이 막혀서, 1초면 끝날 요청이 /async-block이 끝날 때까지 기다립니다. 
        # 이벤트 루프 일꾼 1명이 time.sleep으로 멈춰 있어서 다른 요청을 집어 들 수 없기 때문입니다.
#   2) 실습 02(get_db)의 create_user를 async def로 바꾸면 어떤 문제가 생길까?
        # create_user는 pymysql로 DB 응답을 await 없이 기다리는 동기 코드입니다.
        # async def로 바꾸면 DB를 기다리는 동안 이벤트 루프 전체가 멈춰서 서버가 느려지므로, 동기 DB 코드는 def로 두는 게 안전합니다.
#   3) /sync 의 쓰레드 이름이 모두 'AnyIO worker thread'인 이유는? (05의 thread_name_prefix 참고)
        # 쓰레드 이름이 모두 AnyIO worker thread인 것은 풀의 일꾼들이 같은 이름표를 달고 있기 때문
# ---------------------------------------------------------------------
