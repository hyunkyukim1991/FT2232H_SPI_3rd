# README for FT2232H_SPI_3rd

이 폴더는 FT2232H 기반 레지스터 컨트롤러의 모듈화된 최신 버전입니다.

## 주요 폴더 구조
- controller/: 메인 윈도우, 트리/비트/필드/데이터 매니저 등 컨트롤러 클래스
- comm/: FT2232H 하드웨어 통신 추상화
- utils/: 데이터 저장, 엑셀 파싱 등 유틸리티
- ui/: UI 파일 및 바인딩 코드, 커스텀 위젯
- data/: 샘플 데이터 파일 (엑셀, json 등)

## 실행 방법
1. `main.py`를 FT2232H_SPI_3rd 폴더에서 실행하세요.
2. 필요한 경우 `requirements.txt`로 의존성 설치: `pip install -r requirements.txt`
3. UI 및 커스텀 위젯은 `ui/` 폴더에 있습니다.

## 주의사항
- UI 파일(`register_controller.ui`)과 바인딩 파이썬(`register_controller_ui.py`)이 반드시 존재해야 합니다.
- `uint32_spinbox.py`는 커스텀 32비트 SpinBox 위젯입니다.
- 샘플 데이터 파일이 필요하면 `data/` 폴더에 복사하세요.

---

This folder is the modularized, clean version of the FT2232H register controller project.
