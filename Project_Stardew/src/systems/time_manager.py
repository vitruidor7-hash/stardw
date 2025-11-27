import time

class TimeManager:
    def __init__(self):
        # --- CONFIGURATION ---
        # CHANGED: 1.0 means 1 real second = 1 game minute.
        # A full day (6am - 2am) will take about 20 real minutes.
        self.REAL_SECONDS_PER_GAME_MINUTE = 1.0

        # --- STATE ---
        self.game_minutes = 0
        self.game_hours = 6  # Start at 6:00 AM
        self.day = 1
        self.year = 1

        self.seasons = ["Spring", "Summer", "Fall", "Winter"]
        self.current_season_index = 0
        self.days_per_season = 28

        self.timer = 0.0
        self.paused = False

    def update(self, dt):
        if self.paused:
            return

        self.timer += dt

        while self.timer >= self.REAL_SECONDS_PER_GAME_MINUTE:
            self.timer -= self.REAL_SECONDS_PER_GAME_MINUTE
            self._advance_minute()

    def _advance_minute(self):
        self.game_minutes += 10 # Tick by 10 minutes

        if self.game_minutes >= 60:
            self.game_minutes = 0
            self.game_hours += 1
            # print(f"[SIGNAL] New Hour: {self.game_hours}:00") # Optional Debug

        if self.game_hours >= 24:
            self.game_hours = 0
            self._advance_day()

    def _advance_day(self):
        self.day += 1
        if self.day > self.days_per_season:
            self.day = 1
            self._advance_season()

    def _advance_season(self):
        self.current_season_index += 1
        if self.current_season_index >= len(self.seasons):
            self.current_season_index = 0
            self.year += 1

    def get_formatted_time(self):
        period = "AM" if self.game_hours < 12 else "PM"
        display_hour = self.game_hours if self.game_hours <= 12 else self.game_hours - 12
        if display_hour == 0: display_hour = 12

        time_str = f"{display_hour:02}:{self.game_minutes:02} {period}"
        date_str = f"{self.seasons[self.current_season_index]} {self.day}, Year {self.year}"
        return f"{time_str} | {date_str}"

    def is_night(self):
        return self.game_hours >= 18 or self.game_hours < 6