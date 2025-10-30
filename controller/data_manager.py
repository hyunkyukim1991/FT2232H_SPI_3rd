# 데이터 관리 예시

class DataManager:
    """레지스터/필드/트리 데이터 임시 저장 및 관리"""
    def __init__(self):
        self.data = {}

    def set_data(self, key, value):
        self.data[key] = value

    def get_data(self, key, default=None):
        return self.data.get(key, default)

    def clear(self):
        self.data.clear()

    def get_all(self):
        return self.data.copy()
