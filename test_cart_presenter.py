# test_cart_presenter.py - tests for the cart panel presenter, no window needed
from unittest.mock import Mock

import pytest

from cart_presenter import CartPresenter
from cart_service import CartItem, CartService
from interfaces import CartRow, ICartView
from services import CourseService
from student import Student

DANA = Student("1", "Dana", "cs")
NOA = Student("3", "Noa", "cs", is_excellent=True)


@pytest.fixture
def view():
    return Mock(spec=ICartView)


@pytest.fixture
def cart():
    c = Mock(spec=CartService)
    c.items.return_value = []
    c.total.return_value = 0
    return c


@pytest.fixture
def presenter(view, cart):
    return CartPresenter(view, cart)


def test_subscribes_to_cart_changes(presenter, cart):
    cart.subscribe.assert_called_once_with(presenter.refresh)


def test_empty_cart_shows_message_and_disables_clear(presenter, view):
    presenter.show_student(DANA)
    view.show_empty.assert_called_once_with("Dana's cart is empty")
    view.set_clear_enabled.assert_called_once_with(False)
    view.show_cart.assert_not_called()


def test_cart_with_items_shows_rows_and_total(presenter, view, cart):
    cart.items.return_value = [CartItem("101", "Intro", 90.0), CartItem("202", "DS", 135.0)]
    cart.total.return_value = 225.0

    presenter.show_student(DANA)

    view.show_cart.assert_called_once_with(
        [CartRow("101", "Intro", "90.00"), CartRow("202", "DS", "135.00")], "225.00")
    view.set_clear_enabled.assert_called_once_with(True)
    view.show_empty.assert_not_called()


def test_switching_student_shows_their_cart(presenter, view, cart):
    presenter.show_student(DANA)
    presenter.show_student(NOA)
    cart.items.assert_called_with(NOA)
    view.show_empty.assert_called_with("Noa's cart is empty")


def test_refresh_before_any_student_does_nothing(presenter, view):
    presenter.refresh()
    assert view.mock_calls == []


def test_panel_updates_when_course_added():
    # real CartService: the add itself must push the change to the panel
    real_cart = CartService(CourseService(db={"cs": [
        {"id": "101", "name": "Intro", "prereqs": [], "price": 100}]}))
    view = Mock(spec=ICartView)
    presenter = CartPresenter(view, real_cart)
    presenter.show_student(DANA)

    real_cart.add(DANA, "101")

    view.show_cart.assert_called_once_with([CartRow("101", "Intro", "90.00")], "90.00")


# --- STU-602: remove and clear ---

def test_remove_clicked_removes_from_current_student(presenter, cart):
    presenter.show_student(DANA)
    presenter.on_remove_clicked("101")
    cart.remove.assert_called_once_with(DANA, "101")


def test_clear_asks_and_clears_when_user_says_yes(presenter, view, cart):
    cart.items.return_value = [CartItem("101", "Intro", 90.0), CartItem("202", "DS", 135.0)]
    view.confirm.return_value = True
    presenter.show_student(DANA)

    presenter.on_clear_clicked()

    view.confirm.assert_called_once_with("Remove all 2 courses from Dana's cart?")
    cart.clear.assert_called_once_with(DANA)


def test_clear_does_nothing_when_user_says_no(presenter, view, cart):
    cart.items.return_value = [CartItem("101", "Intro", 90.0)]
    view.confirm.return_value = False
    presenter.show_student(DANA)

    presenter.on_clear_clicked()

    view.confirm.assert_called_once_with("Remove all 1 course from Dana's cart?")
    cart.clear.assert_not_called()


def test_clear_on_empty_cart_does_not_ask(presenter, view, cart):
    presenter.show_student(DANA)
    presenter.on_clear_clicked()
    view.confirm.assert_not_called()
    cart.clear.assert_not_called()


def test_remove_and_clear_before_any_student_do_nothing(presenter, view, cart):
    presenter.on_remove_clicked("101")
    presenter.on_clear_clicked()
    cart.remove.assert_not_called()
    view.confirm.assert_not_called()
