import customtkinter as ctk

PALETTE = {
    "bg_dark": "#141416",         # Deep charcoal sidebar & headers
    "bg_card_dark": "#1F1F23",    # Elevated dark card
    "bg_main": "#F4F4F6",         # Clean light workspace
    "white": "#FFFFFF",
    "yellow": "#FACC15",          # Primary vibrant yellow
    "yellow_hover": "#EAB308",    # Rich amber-yellow hover
    "yellow_soft": "#FEF9C3",     # Soft yellow highlight
    "text_dark": "#18181B",
    "text_light": "#FAFAFA",
    "text_muted": "#71717A",
    "border": "#E4E4E7",
    "danger": "#DC2626",
    "success": "#16A34A",
}


def configure_ctk():
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")


class PrimaryButton(ctk.CTkButton):
    def __init__(self, master, text, command=None, width=160, height=38, font=("Tahoma", 13), **kwargs):
        super().__init__(
            master,
            text=text,
            command=command,
            width=width,
            height=height,
            corner_radius=8,
            fg_color=PALETTE["yellow"],
            hover_color=PALETTE["yellow_hover"],
            text_color=PALETTE["text_dark"],
            font=font,
            **kwargs,
        )


class DarkButton(ctk.CTkButton):
    def __init__(self, master, text, command=None, width=160, height=38, font=("Tahoma", 13), **kwargs):
        super().__init__(
            master,
            text=text,
            command=command,
            width=width,
            height=height,
            corner_radius=8,
            fg_color=PALETTE["bg_dark"],
            hover_color="#2E2E34",
            text_color=PALETTE["yellow"],
            font=font,
            **kwargs,
        )


class SectionCard(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            fg_color=PALETTE["white"],
            corner_radius=12,
            border_width=1,
            border_color=PALETTE["border"],
            **kwargs,
        )