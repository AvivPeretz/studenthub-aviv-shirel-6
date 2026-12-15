# test_presenter.py - בדיקות למסך, בלי לפתוח מסך
#
# הרעיון: במקום חלון אמיתי, מזריקים ל-Presenter "View מזויף" (Mock).
# ה-Mock זוכר כל קריאה שקיבלה, ואנחנו בודקים: מה ה-Presenter אמר למסך להציג?
#
# Mock(spec=ICourseView): ה-Mock מכיר רק את המתודות של הממשק.
# אם ה-Presenter יקרא למתודה שלא קיימת בממשק (טעות כתיב, או מתודה של Qt), הבדיקה תיכשל.
from unittest.mock import Mock

import pytest

from cart_service import AddResult, CartItem, CartService
from course_presenter import CoursePresenter
from interfaces import CourseRow, ICourseView
from services import CourseService
from student import Student

TEST_DB = {
    "cs": [
        {"id": "101", "name": "Intro", "prereqs": [], "price": 100},
        {"id": "202", "name": "DS", "prereqs": ["101"], "price": 150},
    ],
    "math": [],
}

STUDENTS = {
    "1": Student("1", "Dana", "cs"),
    "3": Student("3", "Noa", "cs", is_excellent=True),
}


@pytest.fixture
def view():
    v = Mock(spec=ICourseView)
    v.get_selected_student_id.return_value = "1"      # "המשתמש בחר" את דנה
    v.get_selected_department.return_value = "cs"     # ואת cs
    return v


@pytest.fixture
def cart():
    # step-4: גם את העגלה מחליפים ב-Mock. בודקים את ה-Presenter, לא את העגלה
    c = Mock(spec=CartService)
    c.items.return_value = []
    c.total.return_value = 0
    return c


@pytest.fixture
def presenter(view, cart):
    return CoursePresenter(view, CourseService(db=TEST_DB), cart, STUDENTS)


def test_selection_shows_courses_with_student_discount(presenter, view):
    # ACT: ה-View מדווח "הבחירה השתנתה"
    presenter.on_selection_changed()

    # ASSERT: ה-Presenter אמר למסך להציג בדיוק את השורות האלה
    view.show_courses.assert_called_once_with([
        CourseRow("101", "Intro", "None", "100.00", "90.00", True),
        CourseRow("202", "DS", "Intro (101)", "150.00", "135.00", True),
    ])


def test_selection_shows_status_line(presenter, view):
    presenter.on_selection_changed()
    view.show_status.assert_called_once_with("2 courses in 'cs' - prices for Dana")


def test_excellent_student_gets_25_percent(presenter, view):
    view.get_selected_student_id.return_value = "3"     # נועה, מצטיינת
    presenter.on_selection_changed()

    rows = view.show_courses.call_args.args[0]          # הארגומנט הראשון של הקריאה
    assert [r.final_price for r in rows] == ["75.00", "112.50"]


def test_empty_department_shows_empty_list_and_message(presenter, view):
    view.get_selected_department.return_value = "math"
    presenter.on_selection_changed()

    view.show_courses.assert_called_once_with([])
    view.show_status.assert_called_once_with("No courses in 'math' yet")


def test_start_fills_choices_then_shows_courses(presenter, view):
    presenter.start()

    view.set_students.assert_called_once_with([("1", "Dana (cs)"), ("3", "Noa (cs, excellent)")])
    view.set_departments.assert_called_once_with(["cs", "math"])
    view.show_courses.assert_called_once()
    # הסדר חשוב: קודם ממלאים את התפריטים, ורק אז מציגים קורסים
    names = [c[0] for c in view.mock_calls]
    assert names.index("set_departments") < names.index("show_courses")


# --- step-4: העגלה ---

def test_add_clicked_adds_for_selected_student_and_reports(presenter, view, cart):
    cart.add.return_value = AddResult.ADDED
    cart.items.return_value = [CartItem("101", "Intro", 90.0)]
    cart.total.return_value = 90.0

    presenter.on_add_clicked("101")

    cart.add.assert_called_once_with(STUDENTS["1"], "101")       # בשם דנה, הסטודנטית שנבחרה
    view.show_card_status.assert_called_once_with("101", "Added to your cart")
    view.show_cart_summary.assert_called_once_with(1, "90.00")


@pytest.mark.parametrize("result, message", [
    (AddResult.ALREADY_IN_CART, "Already in your cart"),
    (AddResult.UNKNOWN_COURSE, "Course not found"),
])
def test_add_clicked_shows_message_per_result(presenter, view, cart, result, message):
    cart.add.return_value = result
    presenter.on_add_clicked("101")
    view.show_card_status.assert_called_once_with("101", message)


def test_switching_student_shows_their_cart(presenter, view, cart):
    view.get_selected_student_id.return_value = "3"
    presenter.on_selection_changed()
    cart.items.assert_called_with(STUDENTS["3"])
    view.show_cart_summary.assert_called_once_with(0, "0.00")


# --- STU-601: tell the cart panel who is selected ---

def test_selection_reports_current_student_to_callback(view, cart):
    seen = []
    presenter = CoursePresenter(view, CourseService(db=TEST_DB), cart, STUDENTS,
                                on_student_changed=seen.append)
    view.get_selected_student_id.return_value = "3"
    presenter.on_selection_changed()
    assert seen == [STUDENTS["3"]]


def test_callback_is_optional(presenter, view):
    presenter.on_selection_changed()      # no callback given, must not fail
    view.show_courses.assert_called_once()


def test_department_change_does_not_report_same_student_again(view, cart):
    seen = []
    presenter = CoursePresenter(view, CourseService(db=TEST_DB), cart, STUDENTS,
                                on_student_changed=seen.append)
    presenter.on_selection_changed()                      # Dana, cs
    view.get_selected_department.return_value = "math"
    presenter.on_selection_changed()                      # still Dana, only the department changed
    assert seen == [STUDENTS["1"]]


# --- STU-602: top summary follows cart changes ---

def test_cart_changed_refreshes_summary_for_current_student(presenter, view, cart):
    cart.items.return_value = [CartItem("202", "DS", 135.0)]
    cart.total.return_value = 135.0

    presenter.on_cart_changed()

    cart.items.assert_called_with(STUDENTS["1"])
    view.show_cart_summary.assert_called_once_with(1, "135.00")


def test_removed_course_card_loses_added_message(presenter, view, cart):
    cart.items.return_value = [CartItem("101", "Intro", 90.0), CartItem("202", "DS", 135.0)]
    presenter.on_selection_changed()
    cart.items.return_value = [CartItem("202", "DS", 135.0)]    # 101 was removed

    presenter.on_cart_changed()

    view.show_card_status.assert_called_once_with("101", "")


# --- Bonus: "In your cart" on the card ---

def test_cards_of_courses_in_cart_are_marked(presenter, view, cart):
    cart.items.return_value = [CartItem("101", "Intro", 90.0)]
    presenter.on_selection_changed()
    view.set_card_in_cart.assert_any_call("101", True)
    view.set_card_in_cart.assert_any_call("202", False)


def test_switching_student_marks_their_cart(presenter, view, cart):
    cart.items.side_effect = lambda s: [CartItem("202", "DS", 135.0)] if s.id == "3" else []
    view.get_selected_student_id.return_value = "3"
    presenter.on_selection_changed()
    view.set_card_in_cart.assert_any_call("202", True)
    view.set_card_in_cart.assert_any_call("101", False)


def test_cart_change_updates_card_marks(presenter, view, cart):
    cart.items.return_value = [CartItem("101", "Intro", 90.0)]
    presenter.on_selection_changed()
    view.set_card_in_cart.reset_mock()
    cart.items.return_value = []                # 101 was removed

    presenter.on_cart_changed()

    view.set_card_in_cart.assert_any_call("101", False)
    view.set_card_in_cart.assert_any_call("202", False)


def test_add_with_real_cart_marks_the_card(view):
    # real CartService: the add must reach the card through the cart listener
    service = CourseService(db=TEST_DB)
    real_cart = CartService(service)
    presenter = CoursePresenter(view, service, real_cart, STUDENTS)
    real_cart.subscribe(presenter.on_cart_changed)     # same wiring as app.py
    presenter.on_selection_changed()
    view.set_card_in_cart.reset_mock()

    presenter.on_add_clicked("101")

    view.set_card_in_cart.assert_any_call("101", True)
    view.set_card_in_cart.assert_any_call("202", False)
