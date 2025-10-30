import pandas as pd
import json


class ExcelParser:
    @staticmethod
    def load_excel(file_path):
        """엑셀 파일을 읽어서 병합된 셀 정보와 함께 JSON 구조로 변환"""
        import pandas as pd
        from openpyxl import load_workbook

        df = pd.read_excel(file_path, header=None)
        wb = load_workbook(file_path)
        ws = wb.active
        merged_ranges = ws.merged_cells.ranges

        data = {"Device": {}}
        field_meanings = {}

        # Meaning 열 위치 찾기
        meaning_positions = []
        for row_idx in range(len(df)):
            for col_idx in range(len(df.columns)):
                cell_value = df.iat[row_idx, col_idx]
                if pd.notna(cell_value) and str(cell_value).strip() == "Meaning":
                    meaning_positions.append((row_idx, col_idx))

        # 각 Meaning 테이블에서 정보 수집
        for table_idx, (meaning_row, meaning_col) in enumerate(meaning_positions):
            name_col = meaning_col - 4
            if name_col < 0:
                continue
            for data_row_idx in range(meaning_row + 1, len(df)):
                if data_row_idx >= len(df):
                    break
                data_row = df.iloc[data_row_idx]
                name_val = data_row.iloc[name_col] if name_col < len(data_row) else None
                meaning_val = data_row.iloc[meaning_col] if meaning_col < len(data_row) else None
                if pd.notna(name_val) and pd.notna(meaning_val):
                    name_str = str(name_val).strip()
                    meaning_str = str(meaning_val).strip()
                    if name_str == "Name":
                        break
                    if name_str and meaning_str and meaning_str != "nan":
                        field_meanings[name_str] = meaning_str
                elif pd.isna(name_val) and pd.isna(meaning_val):
                    empty_count = 0
                    for check_row in range(data_row_idx, min(data_row_idx + 3, len(df))):
                        check_data = df.iloc[check_row]
                        if pd.isna(check_data.iloc[name_col]) and pd.isna(check_data.iloc[meaning_col]):
                            empty_count += 1
                    if empty_count >= 2:
                        break

        # 병합된 셀 정보 저장
        merged_info = {}
        for merged_range in merged_ranges:
            min_row, min_col = merged_range.min_row - 1, merged_range.min_col - 1
            max_row, max_col = merged_range.max_row - 1, merged_range.max_col - 1
            for r in range(min_row, max_row + 1):
                for c in range(min_col, max_col + 1):
                    merged_info[(r, c)] = {
                        'min_row': min_row, 'max_row': max_row,
                        'min_col': min_col, 'max_col': max_col,
                        'is_master': (r == min_row and c == min_col)
                    }

        # "Addr" 문자열이 포함된 셀 찾기
        for row_idx, row in df.iterrows():
            for col_idx, cell in enumerate(row):
                if isinstance(cell, str) and "Addr" in cell:
                    addr_col = col_idx
                    reg_col = col_idx + 1
                    desc_col = col_idx + 2
                    addr_value = str(df.iat[row_idx, addr_col + 1]).strip()
                    desc_value = str(df.iat[row_idx, desc_col]).strip()
                    if not addr_value or addr_value == "nan":
                        continue
                    reg_dict = {"Description": desc_value}
                    bit_row = None
                    name_row = None
                    default_row = None
                    for search_row in range(row_idx + 1, min(row_idx + 10, len(df))):
                        first_cell = str(df.iat[search_row, col_idx]).strip()
                        if first_cell == "Bit":
                            bit_row = search_row
                        elif first_cell == "Name":
                            name_row = search_row
                        elif first_cell == "Default":
                            default_row = search_row
                            break
                    if bit_row is None or name_row is None or default_row is None:
                        continue
                    bit_fields = {}
                    for bit_col in range(addr_col + 1, min(addr_col + 17, len(df.columns))):
                        bit_num_cell = df.iat[bit_row, bit_col]
                        name_cell = df.iat[name_row, bit_col]
                        default_cell = df.iat[default_row, bit_col]
                        if pd.isna(bit_num_cell):
                            continue
                        try:
                            bit_num = int(bit_num_cell)
                        except:
                            continue
                        field_name = ""
                        if not pd.isna(name_cell):
                            field_name = str(name_cell).strip()
                        merge_info_cell = merged_info.get((name_row, bit_col))
                        if merge_info_cell:
                            master_name = df.iat[merge_info_cell['min_row'], merge_info_cell['min_col']]
                            if not pd.isna(master_name):
                                field_name = str(master_name).strip()
                            upper_bit = 15 - (merge_info_cell['min_col'] - addr_col - 1)
                            lower_bit = 15 - (merge_info_cell['max_col'] - addr_col - 1)
                            if upper_bit < lower_bit:
                                upper_bit, lower_bit = lower_bit, upper_bit
                        else:
                            upper_bit = lower_bit = bit_num
                        default_val = 0
                        if not pd.isna(default_cell):
                            try:
                                default_val = int(default_cell)
                            except:
                                default_val = 0
                        if field_name and field_name not in ["nan", ""]:
                            clean_name = field_name.replace("<", "").replace(">", "").replace(":", "_").replace(" ", "_")
                            clean_name = clean_name.replace("'", "").replace("b", "")
                            if clean_name not in bit_fields:
                                field_meaning = field_meanings.get(field_name, f"{field_name} bits {upper_bit}:{lower_bit}" if upper_bit != lower_bit else f"{field_name} bit {upper_bit}")
                                bit_fields[clean_name] = {
                                    "upper": upper_bit,
                                    "lower": lower_bit,
                                    "value": default_val,
                                    "Meaning": field_meaning
                                }
                    reg_dict.update(bit_fields)
                    data["Device"][addr_value] = reg_dict
        return data

    @staticmethod
    def save_json(data, file_path):
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
