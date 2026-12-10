import customtkinter as ctk
from database import DatabaseManager
from theme import configure_ctk
from screens import LoginView, MainWorkspace


class CarWorkshopApplication(ctk.CTk):
    def __init__(self):
        super().__init__()
        configure_ctk()
        self.title("WE CAN FIX IT — نظام إدارة ورشة السيارات")
        self.geometry("1260x760")
        self.minsize(1100, 680)

        self.db = DatabaseManager()
        self.current_view = None
        self.open_login()

    def _swap_view(self, new_view):
        if self.current_view is not None:
            self.current_view.destroy()
        self.current_view = new_view
        self.current_view.pack(fill="both", expand=True)

    def open_login(self):
        self._swap_view(LoginView(self, self.db, on_success=self.open_workspace))

    def open_workspace(self, user: dict):
        self._swap_view(MainWorkspace(self, self.db, user=user, on_logout=self.open_login))


if __name__ == "__main__":
    app = CarWorkshopApplication()
    app.mainloop()