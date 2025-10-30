# FT2232H 하드웨어 통신 추상화 예시

class FT2232HComm:
    """FT2232H 하드웨어 통신 (SPI/I2C/UART) 추상화 및 실제 구현"""
    def __init__(self, protocol="SPI", url="ftdi://ftdi:2232h/1", freq=1000000, spi_mode=0, uart_config="8N1"):
        self.protocol = protocol
        self.url = url
        self.freq = freq
        self.spi_mode = spi_mode
        self.uart_config = uart_config
        self.connected = False
        self.spi_controller = None
        self.spi = None
        self.i2c_controller = None
        self.i2c = None
        self.uart_serial = None

    def connect(self):
        try:
            from pyftdi.spi import SpiController
            from pyftdi.i2c import I2cController
            from pyftdi.serialext import serial_for_url
        except ImportError:
            raise RuntimeError("pyftdi 라이브러리가 필요합니다. pip install pyftdi")

        if self.protocol == "SPI":
            self.spi_controller = SpiController()
            self.spi_controller.configure(self.url)
            self.spi = self.spi_controller.get_port(cs=0, freq=self.freq, mode=self.spi_mode)
            self.connected = True
        elif self.protocol == "I2C":
            self.i2c_controller = I2cController()
            self.i2c_controller.configure(self.url)
            self.i2c = self.i2c_controller.get_port(0x50)  # 기본 I2C 주소
            self.connected = True
        elif self.protocol == "UART":
            uart_url = self.url.replace('ftdi://', 'ftdi://', 1) + f'?baudrate={self.freq}'
            self.uart_serial = serial_for_url(uart_url)
            self.connected = True
        else:
            raise ValueError(f"지원하지 않는 프로토콜: {self.protocol}")

    def disconnect(self):
        if self.spi_controller:
            self.spi_controller.close()
            self.spi_controller = None
            self.spi = None
        if self.i2c_controller:
            self.i2c_controller.close()
            self.i2c_controller = None
            self.i2c = None
        if self.uart_serial:
            self.uart_serial.close()
            self.uart_serial = None
        self.connected = False

    def write_register(self, addr, value):
        if not self.connected:
            raise RuntimeError("FT2232H가 연결되지 않았습니다.")
        if self.protocol == "SPI" and self.spi:
            write_cmd = (addr & 0x7F)
            data_byte3 = (value >> 24) & 0xFF
            data_byte2 = (value >> 16) & 0xFF
            data_byte1 = (value >> 8) & 0xFF
            data_byte0 = value & 0xFF
            self.spi.exchange([write_cmd, data_byte3, data_byte2, data_byte1, data_byte0])
        elif self.protocol == "I2C" and self.i2c:
            data_bytes = [addr, (value >> 24) & 0xFF, (value >> 16) & 0xFF, (value >> 8) & 0xFF, value & 0xFF]
            self.i2c.write(data_bytes)
        elif self.protocol == "UART" and self.uart_serial:
            cmd_str = f"W,{addr:02X},{value:08X}\n"
            self.uart_serial.write(cmd_str.encode())
        else:
            raise RuntimeError("프로토콜별 연결이 없습니다.")

    def read_register(self, addr):
        if not self.connected:
            raise RuntimeError("FT2232H가 연결되지 않았습니다.")
        if self.protocol == "SPI" and self.spi:
            read_cmd = 0x80 | (addr & 0x7F)
            response = self.spi.exchange([read_cmd, 0x00, 0x00, 0x00, 0x00])
            if len(response) >= 5:
                value = (response[1] << 24) | (response[2] << 16) | (response[3] << 8) | response[4]
            else:
                value = 0
            return value
        elif self.protocol == "I2C" and self.i2c:
            self.i2c.write([addr])
            response = self.i2c.read(4)
            if len(response) >= 4:
                value = (response[0] << 24) | (response[1] << 16) | (response[2] << 8) | response[3]
            else:
                value = 0
            return value
        elif self.protocol == "UART" and self.uart_serial:
            cmd_str = f"R,{addr:02X}\n"
            self.uart_serial.write(cmd_str.encode())
            import time
            time.sleep(0.1)
            response = self.uart_serial.read(20)
            try:
                response_str = response.decode().strip()
                if response_str.startswith('0x'):
                    value = int(response_str, 16)
                else:
                    value = int(response_str, 16)
            except:
                value = 0
            return value
        else:
            raise RuntimeError("프로토콜별 연결이 없습니다.")
