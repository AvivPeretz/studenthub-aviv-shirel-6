# app.py - Composition Root (שורש ההרכבה)
# המקום היחיד במערכת שמכיר את כל החלקים, יוצר אותם ומחבר ביניהם.
# Model ו-View לא מכירים זה את זה. ה-Presenter מכיר את שניהם, רק דרך מה שהזריקו לו.
import sys

from PyQt6.QtWidgets import QApplication

from data import COURSES_DB
from services import CourseService
from student import Student
from cart_service import CartService
from course_presenter import CoursePresenter
from cart_presenter import CartPresenter
from gui_main import MainWindow


def run_app():
    app = QApplication(sys.argv)

    service = CourseService(db=COURSES_DB)                           # Model
    cart = CartService(service)                                      # Model (משתמש בקטלוג)
    students = {s.id: s for s in [
        Student("1", "Dana", "cs"),
        Student("2", "Yossi", "math"),
        Student("3", "Noa", "cs", is_excellent=True),
    ]}
    window = MainWindow()                                            # View
    cart_presenter = CartPresenter(window.cart_panel, cart)          # Presenter of the cart panel
    presenter = CoursePresenter(window, service, cart, students,     # Presenter
                                on_student_changed=cart_presenter.show_student)
    window.set_presenter(presenter)                                  # View ← Presenter (לדיווח)

    # STU-602: the panel reports to its presenter, and the top summary follows any cart change
    window.cart_panel.removeClicked.connect(cart_presenter.on_remove_clicked)
    window.cart_panel.clearClicked.connect(cart_presenter.on_clear_clicked)
    cart.subscribe(presenter.on_cart_changed)
    presenter.start()

    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    run_app()
