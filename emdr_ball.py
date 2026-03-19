import tkinter as tk
import time
import math


class EMDRBall:
    DURATION_MS = 6000
    FPS = 60
    BALL_RADIUS = int(40 * math.sqrt(1.5))  # 50% more area → r * √1.5 ≈ 49
    MARGIN = 80
    BG_COLOR = "#87CEEB"      # sky blue
    BALL_COLOR = "#FFFACD"    # lemon chiffon (pale yellow)
    CLOUD_COLOR = "white"

    # Cloud layout: (center_x_frac, center_y_frac, half_w_frac, half_h_frac)
    # All placed in the upper third of the screen
    CLOUDS = [
        (0.12, 0.10, 0.07, 0.035),
        (0.35, 0.06, 0.09, 0.040),
        (0.60, 0.12, 0.08, 0.032),
        (0.80, 0.07, 0.10, 0.038),
        (0.25, 0.20, 0.06, 0.028),
        (0.70, 0.22, 0.07, 0.030),
    ]

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("EMDR Ball")
        self.root.attributes("-fullscreen", True)
        self.root.configure(bg=self.BG_COLOR)

        self.canvas = tk.Canvas(self.root, bg=self.BG_COLOR, highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)

        self.root.update()

        self.ball = self.canvas.create_oval(
            self.MARGIN - self.BALL_RADIUS,
            self.canvas.winfo_height() // 2 - self.BALL_RADIUS,
            self.MARGIN + self.BALL_RADIUS,
            self.canvas.winfo_height() // 2 + self.BALL_RADIUS,
            fill=self.BALL_COLOR,
            outline="",
        )

        self._draw_clouds()

        self.going_right = True
        self.start_time = time.monotonic()

        self.root.bind("<Escape>", lambda _: self.root.destroy())
        self.root.bind("<F11>", self._toggle_fullscreen)
        self.root.bind("<space>", self._toggle_pause)
        self.canvas.bind("<Configure>", lambda _: self._draw_clouds())

        self.paused = False
        self.pause_elapsed = 0.0

        self._animate()
        self.root.mainloop()

    def _draw_clouds(self):
        self.canvas.delete("cloud")
        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        if w < 2 or h < 2:
            return
        for cx_f, cy_f, hw_f, hh_f in self.CLOUDS:
            cx, cy = w * cx_f, h * cy_f
            hw, hh = w * hw_f, h * hh_f
            # Three overlapping ovals per cloud for a puffy look
            for dx, dy, sx, sy in [
                (0,      0,    1.0, 1.0),
                (-hw*0.6, hh*0.2, 0.7, 0.8),
                ( hw*0.6, hh*0.2, 0.7, 0.8),
            ]:
                self.canvas.create_oval(
                    cx + dx - hw * sx, cy + dy - hh * sy,
                    cx + dx + hw * sx, cy + dy + hh * sy,
                    fill=self.CLOUD_COLOR, outline="", tags="cloud",
                )
        self.canvas.tag_raise(self.ball)

    def _toggle_fullscreen(self, _=None):
        state = self.root.attributes("-fullscreen")
        self.root.attributes("-fullscreen", not state)

    def _toggle_pause(self, _=None):
        if self.paused:
            self.start_time = time.monotonic() - self.pause_elapsed
            self.paused = False
            self._animate()
        else:
            self.pause_elapsed = time.monotonic() - self.start_time
            self.paused = True

    def _animate(self):
        if self.paused:
            return

        elapsed_ms = (time.monotonic() - self.start_time) * 1000
        progress = min(elapsed_ms / self.DURATION_MS, 1.0)

        w = self.canvas.winfo_width()
        y = self.canvas.winfo_height() // 2
        left = self.MARGIN
        right = w - self.MARGIN

        if self.going_right:
            x = left + (right - left) * progress
        else:
            x = right - (right - left) * progress

        self.canvas.coords(
            self.ball,
            x - self.BALL_RADIUS,
            y - self.BALL_RADIUS,
            x + self.BALL_RADIUS,
            y + self.BALL_RADIUS,
        )

        if progress >= 1.0:
            self.going_right = not self.going_right
            self.start_time = time.monotonic()

        self.root.after(1000 // self.FPS, self._animate)


if __name__ == "__main__":
    EMDRBall()
