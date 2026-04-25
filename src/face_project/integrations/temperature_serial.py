from __future__ import annotations

import os
import re
import time


TEMPERATURE_PATTERN = re.compile(r"[-+]?\d+(?:\.\d+)?\s*°?\s*[CF]", re.IGNORECASE)


class TemperatureSerialReader:
    """Read temperature values from a serial port exposed by the sensor module."""

    def __init__(self, port: str | None = None, baud: int | None = None, timeout: float = 0.5) -> None:
        self.port = port or os.getenv("SERIAL_PORT")
        self.baud = baud or int(os.getenv("SERIAL_BAUD", "9600"))
        self.timeout = timeout
        self._connection = None
        self._serial_module = None

        if not self.port:
            raise ValueError("Temperature integration requires SERIAL_PORT to be set.")

    def open(self) -> None:
        if self._connection is not None:
            return

        try:
            import serial
        except ImportError as exc:
            raise RuntimeError("pyserial is required when --enable-temperature is used.") from exc

        self._serial_module = serial
        self._connection = serial.Serial(self.port, self.baud, timeout=self.timeout)

    def close(self) -> None:
        if self._connection is not None:
            self._connection.close()
            self._connection = None

    def read_temperature(self, max_attempts: int = 20, delay: float = 0.1) -> str | None:
        self.open()

        for _ in range(max_attempts):
            raw_line = self._connection.readline().decode("utf-8", errors="ignore").strip()
            if raw_line:
                match = TEMPERATURE_PATTERN.search(raw_line)
                if match:
                    return match.group(0).replace(" ", "")
            if delay > 0:
                time.sleep(delay)

        return None

