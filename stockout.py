"""Сценарий расхода до прихода. Продажи и запас в штуках."""
from dataclasses import dataclass
from fractions import Fraction
from math import ceil

# None — весь день не было остатка. Число 0 — был, но ничего не купили.
SALES = (11, 13, 10, 14, None, None, None)


@dataclass(frozen=True)
class Estimate:
    daily: Fraction
    need: int
    balance: int
    first_short: int | None

    @property
    def shortage(self):
        return max(0, -self.balance)


def estimate(available, days, daily):
    if available < 0 or days < 0 or daily < 0:
        raise ValueError("Нужны неотрицательные значения")
    need = ceil(daily * days)
    first = int(available // daily) + 1 if need > available else None
    return Estimate(daily, need, available - need, first)


def compare(on_hand=60, reserve=6, lead=6, delay=0, sales=SALES):
    if any(type(n) is not int or n < 0 for n in (on_hand, reserve, lead, delay)):
        raise ValueError("Параметры должны быть целыми и неотрицательными")
    if reserve > on_hand:
        raise ValueError("Бронь больше остатка")
    if len(sales) != 7 or any(n is not None and (type(n) is not int or n < 0) for n in sales):
        raise ValueError("Нужна неделя продаж. Пропуски отмечаются None")
    active = [n for n in sales if n is not None]
    if not active:
        raise ValueError("Нет дней с товаром, оценить спрос нельзя")
    return tuple(estimate(on_hand - reserve, lead + delay, Fraction(sum(active), count))
                 for count in (7, len(active)))
