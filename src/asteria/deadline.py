"""Stop waiting after a fixed time."""

from collections.abc import Callable
from concurrent.futures import Future
from contextvars import copy_context
from threading import Thread


class DeadlinePassed(Exception):
    """We stopped waiting. We do not know if the work will still finish."""


def within[T](seconds: float, work: Callable[[], T]) -> T:
    """Return the result, or raise DeadlinePassed.

    Python cannot stop a running call, so the work may continue after we stop waiting. Its late
    answer is thrown away. Use this only for work that changes nothing by itself.
    """
    answer: Future[T] = Future()

    def run() -> None:
        try:
            answer.set_result(work())
        except BaseException as error:
            answer.set_exception(error)

    context = copy_context()
    Thread(target=context.run, args=(run,), daemon=True, name="asteria-limited").start()
    try:
        return answer.result(timeout=max(seconds, 0))
    except TimeoutError:
        if answer.done():
            raise  # The work itself failed with this error.
        raise DeadlinePassed from None
