# cart_service.py - עגלת הקורסים של כל סטודנט (Model)
#
# החלטות עיצוב:
# - לכל סטודנט עגלה משלו (student.id -> פריטים). מחליפים סטודנט במסך? רואים את העגלה שלו.
# - add מחזיר AddResult (enum) ולא True/False או חריגה: שלוש תוצאות שונות,
#   וכל אחת הופכת בממשק להודעה אחרת. אי אפשר "לשכוח" לטפל באחת מהן בשקט.
# - המחיר נשמר ברגע ההוספה (CartItem.final_price), כמו בחנות: מה שראית כשהוספת.
from dataclasses import dataclass
from enum import Enum

from pricing_policy import choose_pricing_strategy
from services import CourseService
from student import Student


class AddResult(Enum):
    ADDED = "added"
    ALREADY_IN_CART = "already_in_cart"
    UNKNOWN_COURSE = "unknown_course"


@dataclass(frozen=True)
class CartItem:
    course_id: str
    name: str
    final_price: float


class CartService:
    def __init__(self, course_service: CourseService, pricing_policy=choose_pricing_strategy):
        self._courses = course_service          # DI: הקטלוג
        self._policy = pricing_policy           # DI: איך בוחרים הנחה (אפשר להזריק אחרת בבדיקה)
        self._carts: dict[str, list[CartItem]] = {}
        self._listeners = []                    # STU-601: called after every change (Observer)

    def subscribe(self, listener):
        """Register a function with no args. It runs after every cart change."""
        self._listeners.append(listener)

    def _notify(self):
        for listener in self._listeners:
            listener()

    def add(self, student: Student, course_id: str) -> AddResult:
        found = self._find_course(course_id)
        if found is None:
            return AddResult.UNKNOWN_COURSE
        course, dept = found

        items = self._carts.setdefault(student.id, [])
        if any(item.course_id == course_id for item in items):
            return AddResult.ALREADY_IN_CART

        strategy = self._policy(student, dept)
        final_price = self._courses.calculate_price(strategy, course["price"])
        items.append(CartItem(course_id, course["name"], final_price))
        self._notify()
        return AddResult.ADDED

    def remove(self, student: Student, course_id: str) -> bool:
        """STU-602: remove one course. True if it was in the cart."""
        items = self._carts.get(student.id, [])
        for item in items:
            if item.course_id == course_id:
                items.remove(item)
                self._notify()
                return True
        return False

    def clear(self, student: Student) -> int:
        """STU-602: empty the cart. Returns how many courses were removed."""
        count = len(self._carts.get(student.id, []))
        if count:
            self._carts[student.id] = []
            self._notify()
        return count

    def items(self, student: Student) -> list[CartItem]:
        return list(self._carts.get(student.id, []))     # עותק: מבחוץ אי אפשר לשנות את העגלה

    def total(self, student: Student) -> float:
        return sum(item.final_price for item in self.items(student))

    def _find_course(self, course_id):
        """(course, dept) לפי מזהה, דרך ה-API הציבורי של הקטלוג בלבד."""
        for dept in self._courses.get_departments():
            for course in self._courses.find_courses_by_dept(dept):
                if course["id"] == course_id:
                    return course, dept
        return None
