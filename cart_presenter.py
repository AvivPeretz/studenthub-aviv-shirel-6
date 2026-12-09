# cart_presenter.py - presenter for the "My cart" panel (STU-601)
# Pure Python, no PyQt import. Tested with Mock(spec=ICartView).
# It does not know CoursePresenter. It hears about changes from CartService (Observer)
# and about the selected student from app.py.
from cart_service import CartService
from interfaces import CartRow, ICartView
from student import Student


class CartPresenter:
    def __init__(self, view: ICartView, cart_service: CartService):
        self.view = view
        self.cart = cart_service
        self.student: Student | None = None
        self.cart.subscribe(self.refresh)       # any cart change -> redraw the panel

    def show_student(self, student: Student):
        """Called when the selected student changes."""
        self.student = student
        self.refresh()

    def refresh(self):
        """Draw the cart of the current student."""
        if self.student is None:
            return
        items = self.cart.items(self.student)
        if not items:
            self.view.show_empty(f"{self.student.name}'s cart is empty")
            self.view.set_clear_enabled(False)
            return
        rows = [CartRow(i.course_id, i.name, f"{i.final_price:.2f}") for i in items]
        self.view.show_cart(rows, f"{self.cart.total(self.student):.2f}")
        self.view.set_clear_enabled(True)
