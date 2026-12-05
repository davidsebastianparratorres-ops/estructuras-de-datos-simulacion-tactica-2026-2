from src.views.app_view import AppView
from src.views.screens.load_screen import LoadScreen
from src.views.screens.planning_screen import PlanningScreen


def main() -> None:
    app = AppView()
    app.register_screen("LOAD", LoadScreen(app))
    app.register_screen("PLANNING", PlanningScreen(app))
    app.run()


if __name__ == "__main__":
    main()