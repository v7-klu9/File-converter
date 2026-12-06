"""File Converter - entry point. Run with:  python main.py"""
from controllers.app_controller import Controller
from views.main_view import MainView

if __name__ == "__main__":
    view = MainView()
    Controller(view)
    view.mainloop()
