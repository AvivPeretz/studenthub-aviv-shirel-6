# StudentHub: Course Search (PyQt + MVP)

נקודת ההתחלה של **תרגיל 6** (הנדסת פיתוח מערכות, אריאל תשפ"ז).
זה הקוד שבו סיימנו את מעבדה 6: מסך חיפוש קורסים במבנה **MVP**, עם כרטיסי קורס, הוספה לעגלה וסיכום עגלה.

## הרצה
```bash
uv venv
.venv\Scripts\activate        # Windows  (Linux/Mac: source .venv/bin/activate)
uv pip install -r requirements.txt
python app.py                  # המסך הגרפי
pytest -q                      # 50 passed
```

## מבנה
| שכבה | קובץ | אחריות |
|---|---|---|
| Composition Root | `app.py` | יוצר את כל החלקים ומחבר אותם |
| View | `gui_main.py` | `MainWindow`: מצייר, עונה "מה נבחר", מדווח ל-Presenter. בלי החלטות |
| View (רכיבים) | `course_card_widget.py`, `cart_summary_widget.py` | רכיבים עצמאיים. מתקשרים החוצה רק דרך Signals |
| חוזה | `interfaces.py` | `ICourseView` (Protocol) ו-`CourseRow` |
| Presenter | `course_presenter.py` | כל ההחלטות של המסך. פייתון טהור, נבדק עם Mock |
| Model | `services.py`, `cart_service.py`, `pricing_policy.py`, `strategies.py`, `student.py`, `data.py` | קטלוג, עגלה, הנחות |
| CLI | `main.py`, `exporters.py` | ממשק שורת הפקודה הישן |
| בדיקות | `test_*.py` | `test_presenter.py` בודק את המסך בלי לפתוח מסך |

## הכללים
1. ה-View לא מחליט כלום. כל `if` שקשור לעסק או לתצוגה נמצא ב-Presenter.
2. ה-Presenter לא מייבא PyQt.
3. כל מתודה חדשה ב-Presenter נבדקת עם `Mock(spec=...)`.

## מה עושים בתרגיל
- **STU-601**: פאנל "העגלה שלי"
- **STU-602**: הסרה וריקון עגלה, עם אישור

הפרטים בקובץ התרגיל.
