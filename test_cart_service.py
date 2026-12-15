# test_cart_service.py
import pytest

from cart_service import AddResult, CartItem, CartService
from services import CourseService
from student import Student
from strategies import DefaultStrategy

DB = {
    "cs": [{"id": "101", "name": "Intro", "prereqs": [], "price": 100}],
    "math": [{"id": "901", "name": "Calc", "prereqs": [], "price": 120}],
}
DANA = Student("1", "Dana", "cs")
YOSSI = Student("2", "Yossi", "math")


@pytest.fixture
def cart():
    return CartService(CourseService(db=DB))


def test_add_existing_course(cart):
    assert cart.add(DANA, "101") is AddResult.ADDED
    assert cart.items(DANA) == [CartItem("101", "Intro", 90.0)]     # 10% לדנה על cs


def test_add_twice_is_reported_not_duplicated(cart):
    cart.add(DANA, "101")
    assert cart.add(DANA, "101") is AddResult.ALREADY_IN_CART
    assert len(cart.items(DANA)) == 1


def test_unknown_course(cart):
    assert cart.add(DANA, "999") is AddResult.UNKNOWN_COURSE
    assert cart.items(DANA) == []


def test_each_student_has_own_cart(cart):
    cart.add(DANA, "101")
    assert cart.items(YOSSI) == []


def test_total_uses_price_per_department(cart):
    cart.add(YOSSI, "101")      # cs למתמטיקאי: בלי הנחה = 100
    cart.add(YOSSI, "901")      # math למתמטיקאי: 120 - 20 = 100
    assert cart.total(YOSSI) == 200


def test_pricing_policy_is_injected():
    no_discounts = CartService(CourseService(db=DB), pricing_policy=lambda s, d: DefaultStrategy())
    no_discounts.add(DANA, "101")
    assert no_discounts.total(DANA) == 100


def test_items_returns_a_copy(cart):
    cart.add(DANA, "101")
    cart.items(DANA).clear()
    assert len(cart.items(DANA)) == 1


# --- STU-601: listeners (Observer) ---

def test_listener_called_after_add(cart):
    calls = []
    cart.subscribe(lambda: calls.append("changed"))
    cart.add(DANA, "101")
    assert calls == ["changed"]


def test_listener_not_called_when_nothing_changed(cart):
    cart.add(DANA, "101")
    calls = []
    cart.subscribe(lambda: calls.append("changed"))
    cart.add(DANA, "101")       # already in cart
    cart.add(DANA, "999")       # unknown course
    assert calls == []


# --- STU-602: remove and clear ---

def test_remove_course_in_cart(cart):
    cart.add(DANA, "101")
    assert cart.remove(DANA, "101") is True
    assert cart.items(DANA) == []


def test_remove_course_not_in_cart(cart):
    assert cart.remove(DANA, "101") is False


def test_remove_only_from_that_student(cart):
    cart.add(DANA, "101")
    cart.add(YOSSI, "101")
    cart.remove(DANA, "101")
    assert len(cart.items(YOSSI)) == 1


def test_clear_returns_how_many_removed(cart):
    cart.add(YOSSI, "101")
    cart.add(YOSSI, "901")
    assert cart.clear(YOSSI) == 2
    assert cart.items(YOSSI) == []


def test_clear_empty_cart_returns_zero(cart):
    assert cart.clear(DANA) == 0


def test_listener_called_after_remove_and_clear(cart):
    cart.add(YOSSI, "101")
    cart.add(YOSSI, "901")
    calls = []
    cart.subscribe(lambda: calls.append("changed"))
    cart.remove(YOSSI, "101")
    cart.clear(YOSSI)
    assert calls == ["changed", "changed"]


def test_listener_not_called_when_nothing_removed(cart):
    calls = []
    cart.subscribe(lambda: calls.append("changed"))
    cart.remove(DANA, "101")
    cart.clear(DANA)
    assert calls == []
