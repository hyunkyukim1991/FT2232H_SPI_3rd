
class TreeManager:
    """레지스터/필드 트리 데이터 관리 및 빌드"""
    def __init__(self):
        self.tree_data = None

    def load_tree(self, data):
        """트리 데이터 구조를 로드"""
        self.tree_data = data

    def get_tree_structure(self):
        """트리 구조 반환 (시트-레지스터-필드 계층)"""
        if not self.tree_data:
            return None
        tree = {}
        for sheet_name, registers in self.tree_data.items():
            tree[sheet_name] = []
            for register in registers:
                reg_info = {
                    'address': register.get('address'),
                    'description': register.get('description'),
                    'fields': []
                }
                for field in register.get('fields', []):
                    reg_info['fields'].append({
                        'name': field.get('name'),
                        'bit_range': field.get('bit_range'),
                        'default_value': field.get('default_value'),
                        'meaning': field.get('meaning', '')
                    })
                tree[sheet_name].append(reg_info)
        return tree

    def get_register(self, address):
        """주소로 레지스터 정보 반환"""
        if not self.tree_data:
            return None
        for sheet_name, registers in self.tree_data.items():
            for register in registers:
                if register.get('address') == address:
                    return register
        return None

    def get_field(self, address, field_name):
        """주소와 필드명으로 필드 정보 반환"""
        reg = self.get_register(address)
        if not reg:
            return None
        for field in reg.get('fields', []):
            if field.get('name') == field_name:
                return field
        return None
