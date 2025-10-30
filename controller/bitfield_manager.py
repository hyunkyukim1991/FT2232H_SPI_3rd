
class BitFieldManager:
    """비트필드 값 관리 및 그룹화"""
    def __init__(self):
        self.bitfields = {}

    def set_bitfield(self, name, value):
        self.bitfields[name] = value

    def get_bitfield(self, name, default=0):
        return self.bitfields.get(name, default)

    def clear(self):
        self.bitfields.clear()

    def group_consecutive_fields(self, bit_info):
        """연속된 같은 이름의 필드들을 그룹화합니다."""
        if not bit_info:
            return []
        groups = []
        sorted_bits = sorted(bit_info, key=lambda x: x['bit'], reverse=True)
        named_bits = [bit for bit in sorted_bits if bit['name'] is not None]
        unnamed_bits = [bit for bit in sorted_bits if bit['name'] is None]
        for bit_data in named_bits:
            bit_num = bit_data['bit']
            field_name = str(bit_data['name']).strip()
            if any(bit_num in group.get('bits', []) for group in groups):
                continue
            extracted_range = self.extract_bit_range_from_name(field_name)
            if extracted_range:
                upper_bit, lower_bit = extracted_range
                clean_name = self.clean_field_name(field_name)
                groups.append({
                    'name': clean_name,
                    'max_bit': upper_bit,
                    'min_bit': lower_bit,
                    'default': bit_data['default'],
                    'bits': list(range(upper_bit, lower_bit - 1, -1))
                })
            else:
                same_name_bits = [b for b in named_bits if str(b['name']).strip() == field_name]
                if len(same_name_bits) == 1:
                    if len(unnamed_bits) >= 15 and bit_num == 15:
                        groups.append({
                            'name': field_name,
                            'max_bit': 15,
                            'min_bit': 0,
                            'default': bit_data['default'],
                            'bits': list(range(15, -1, -1))
                        })
                    else:
                        groups.append({
                            'name': field_name,
                            'max_bit': bit_num,
                            'min_bit': bit_num,
                            'default': bit_data['default'],
                            'bits': [bit_num]
                        })
                else:
                    consecutive_groups = self.find_consecutive_groups(same_name_bits)
                    for group_bits in consecutive_groups:
                        bit_numbers = [b['bit'] for b in group_bits]
                        groups.append({
                            'name': field_name,
                            'max_bit': max(bit_numbers),
                            'min_bit': min(bit_numbers),
                            'default': group_bits[0]['default'],
                            'bits': sorted(bit_numbers, reverse=True)
                        })
        return groups

    def extract_bit_range_from_name(self, field_name):
        import re
        pattern = r'<(\d+):(\d+)>'
        match = re.search(pattern, field_name)
        if match:
            upper = int(match.group(1))
            lower = int(match.group(2))
            return (upper, lower)
        pattern = r'<(\d+)>'
        match = re.search(pattern, field_name)
        if match:
            bit_num = int(match.group(1))
            return (bit_num, bit_num)
        return None

    def clean_field_name(self, field_name):
        import re
        cleaned = re.sub(r'<[^>]+>', '', field_name)
        return cleaned.strip()

    def find_consecutive_groups(self, bits):
        if not bits:
            return []
        sorted_bits = sorted(bits, key=lambda x: x['bit'], reverse=True)
        groups = []
        current_group = [sorted_bits[0]]
        for i in range(1, len(sorted_bits)):
            current_bit = sorted_bits[i]['bit']
            prev_bit = sorted_bits[i-1]['bit']
            if prev_bit - current_bit == 1:
                current_group.append(sorted_bits[i])
            else:
                groups.append(current_group)
                current_group = [sorted_bits[i]]
        groups.append(current_group)
        return groups
