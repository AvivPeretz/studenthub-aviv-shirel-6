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

    # --- STU-602: remove and clear ---
    def on_remove_clicked(self, course_id: str):
        """The panel sent removeClicked. The cart listener redraws the panel."""
        if self.student is None:
            return
        self.cart.remove(self.student, course_id)

    def on_clear_clicked(self):
        """Ask first. Empty cart: nothing to ask, nothing to do."""
        if self.student is None:
            return
        count = len(self.cart.items(self.student))
        if count == 0:
            return
        noun = "course" if count == 1 else "courses"
        if self.view.confirm(f"Remove all {count} {noun} from {self.student.name}'s cart?"):
            self.cart.clear(self.student)
