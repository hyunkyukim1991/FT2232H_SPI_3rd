# 필드/데이터 관리 예시

class FieldManager:
    """필드 값 관리 및 기본값 계산"""
    def __init__(self):
        self.fields = {}

    def set_field(self, name, value):
        self.fields[name] = value

    def get_field(self, name, default=0):
        return self.fields.get(name, default)

    def clear(self):
        self.fields.clear()

    def calculate_register_value_from_fields(self, fields):
        """필드들의 값으로부터 전체 레지스터 값을 계산"""
        total_value = 0
        for field in fields:
            try:
                default_str = str(field.get('default_value', '0')).strip()
                if default_str.startswith('0x') or default_str.startswith('0X'):
                    field_value = int(default_str, 16)
                else:
                    field_value = int(default_str)
                bit_range = field.get('bit_range', '0')
                upper_bit, lower_bit = self.parse_bit_range(bit_range)
                if upper_bit == 0 and lower_bit == 0:
                    upper_bit = field.get('upper_bit', 0)
                    lower_bit = field.get('lower_bit', 0)
                if field_value != 0:
                    total_value = self.insert_field_value_to_register(
                        total_value, field_value, upper_bit, lower_bit
                    )
            except Exception:
                continue
        final_value = total_value & 0xFFFFFFFF
        return final_value

    def parse_bit_range(self, bit_range_str):
        try:
            bit_range_str = str(bit_range_str).strip()
            if ':' in bit_range_str:
                parts = bit_range_str.split(':')
                upper_bit = int(parts[0])
                lower_bit = int(parts[1])
            else:
                upper_bit = lower_bit = int(bit_range_str)
            return upper_bit, lower_bit
        except (ValueError, AttributeError):
            return 0, 0

    def insert_field_value_to_register(self, register_value, field_value, upper_bit, lower_bit):
        if upper_bit >= lower_bit and upper_bit <= 31 and lower_bit >= 0:
            mask = ((1 << (upper_bit - lower_bit + 1)) - 1) << lower_bit
            register_value &= ~mask
            field_mask = (1 << (upper_bit - lower_bit + 1)) - 1
            shifted_value = (field_value & field_mask) << lower_bit
            register_value |= shifted_value
            return register_value & 0xFFFFFFFF
        return register_value
