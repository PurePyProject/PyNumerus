# PyNumerus 계획서

NumPy를 C 확장 없이 순수 파이썬으로 옮긴다. 사용자는 `import numpy as np`를 `import numerus as np`로만 바꾸면 된다.

| 항목 | 내용 |
|---|---|
| PyPI 패키지명 / 임포트명 | `pynumerus` / `numerus` |
| 저장소 | https://github.com/PurePyProject/PyNumerus |
| 기준 원본 | NumPy 2.5.5 (`v2.5.5`, 커밋 `afcbc6d21a88`) |
| 파이썬 | 3.15 기준으로 제작, 3.13 이상 지원 |
| 런타임 의존성 | 없음 (파이썬 표준 라이브러리만 사용) |
| 라이선스 | BSD-3-Clause (NumPy와 동일), 하위 구성 요소는 [라이선스](#8-라이선스) 참고 |
| 저작권 표기 | NumPy Developers 원고지 유지 + HY Project (PPP division) |
| 현재 상태 | 0단계. 패키지 뼈대만 있고 배열 기능은 아직 없음 |

작성일: 2026-12-23

## 1. 원칙

1. **의존성 없음.** 런타임에는 표준 라이브러리만 쓴다. `ctypes`는 `numerus.ctypeslib`와 `ndarray.ctypes`에서만, 실제로 접근할 때 불러온다. `ctypes`가 없어도 나머지는 모두 동작해야 한다.
2. **원본을 옮긴다.** 새로 설계하기보다 NumPy의 C/C++/Cython 코드와 파이썬 코드를 따라간다. 동작이 헷갈리면 NumPy 2.5.5의 실제 결과가 정답이다.
3. **정확성이 속도보다 먼저다.** 느린 것은 허용하지만 다른 답은 버그로 본다.
4. **어디서나 같은 코드.** 플랫폼별 휠을 만들지 않는다. `py3-none-any` 휠 하나가 ARMv6 Raspberry Pi부터 데스크톱까지 동작한다.
5. **상위 프로젝트의 기반이다.** [PyAilurus](https://github.com/PurePyProject/PyAilurus)가 NumPy 대신 PyNumerus에 의존하므로, 그쪽에 필요한 기능을 앞 단계에 둔다.

## 2. "완전 호환"의 범위

### 목표

- 공개 파이썬 API의 이름, 시그니처, 기본값, 반환 dtype과 shape
- 뷰와 복사 의미론, 브로드캐스팅, 타입 승격(NEP 50), 캐스팅 규칙
- 예외 종류와 메시지, 경고, `errstate`
- `repr`/`str` 출력
- `.npy`/`.npz` 파일과 난수 스트림(같은 시드이면 같은 값)
- `__array_ufunc__`, `__array_function__`, `ndarray` 서브클래싱

### 수치 일치 기준

| 종류 | 기준 |
|---|---|
| 정수·불리언·datetime 연산, 인덱싱, 정렬 | 완전 일치 (오버플로 랩어라운드 포함) |
| 부동소수점 사칙연산, `sqrt` | 비트 단위 일치 |
| `sum`, `mean` 등 | NumPy의 pairwise 합산 순서를 옮겨 일치시킴 |
| `exp`, `sin` 등 초월함수 | 4 ULP 이내. 원본도 CPU의 SIMD 경로에 따라 끝자리가 달라짐 |
| `linalg`, `fft` | 원본 테스트의 허용 오차 이내 |

### 구조적으로 불가능하거나 제외하는 것

| 항목 | 이유와 처리 |
|---|---|
| NumPy C API / ABI | SciPy, Numba, Matplotlib처럼 NumPy C API로 컴파일된 패키지는 PyNumerus 배열을 직접 받을 수 없다. 순수 파이썬 패키지만 연동 대상이다. SciPy와 Matplotlib은 순수 파이썬판을 따로 만든다([11절](#11-후속-프로젝트)). |
| `numpy.f2py` | Fortran 컴파일러와 C 확장을 만드는 도구라 목적이 맞지 않는다. 이름은 두고 호출하면 이유를 설명하는 예외를 낸다. |
| 80/128비트 `longdouble` | 표준 라이브러리로 다룰 수 없다. Windows용 NumPy처럼 `float64`와 같은 정밀도로 둔다. |
| `__array_interface__`의 메모리 주소, DLPack | 주소를 얻으려면 `ctypes`가 필요하다. 있으면 제공하고, 없으면 예외를 낸다. |

실제 NumPy와 데이터를 주고받는 길은 버퍼 프로토콜이다. 파이썬 클래스도 `__buffer__`로 다차원 버퍼를 내보낼 수 있다(3.13에서 확인).

## 3. 원본 규모

`v2.5.5` 소스를 직접 센 값이다. 주석과 빈 줄을 포함하며, 테스트 수는 `def test_` 개수라 매개변수화된 실제 실행 수는 더 많다.

| 패키지 | 파이썬 줄 | C/C++/Cython 줄 | 테스트 함수 | 처리 |
|---|---:|---:|---:|---|
| `_core` | 39,157 | 202,080 | 3,580 | C 부분 포팅 (가장 큰 일) |
| `lib` | 26,691 | 0 | 1,378 | 파이썬 코드 이식 |
| `linalg` | 4,596 | 175,906 | 129 | 필요한 LAPACK 루틴만 포팅 |
| `random` | 551 | 23,237 | 676 | Cython/C 포팅 |
| `fft` | 2,141 | 443 + pocketfft | 52 | pocketfft 포팅 |
| `ma` | 12,371 | 0 | 536 | 파이썬 코드 이식 |
| `polynomial` | 12,743 | 0 | 345 | 파이썬 코드 이식 |
| `matrixlib` | 1,129 | 0 | 89 | 파이썬 코드 이식 |
| `testing` | 3,459 | 0 | 116 | 파이썬 코드 이식 |
| `f2py` | 13,286 | 1,906 | 252 | 제외 |

전체 테스트 함수는 7,231개다. 네이티브 줄 수가 그대로 작업량은 아니다. `linalg`의 대부분은 자료형 네 가지로 반복된 f2c 변환 코드이고, `_core`에는 SIMD 분기와 C API 껍데기가 많다. 순수 파이썬에서는 둘 다 한 벌로 줄어든다.

`_core`에서 실제로 옮길 핵심 파일은 다음과 같다.

| 원본 (`numpy/_core/src/`) | 줄 | 옮길 곳 (`src/numerus/_core/`) |
|---|---:|---|
| `umath/ufunc_object.c` | 6,985 | `_ufunc.py` |
| `multiarray/ctors.c`, `array_coercion.c` | 5,599 | `_ctors.py` |
| `multiarray/descriptor.c` | 3,964 | `_descriptor.py` |
| `multiarray/dtype_transfer.c`, `convert_datatype.c` | 7,462 | `_casting.py` |
| `multiarray/mapping.c` | 3,487 | `_mapping.py` |
| `multiarray/item_selection.c` | 3,461 | `_selection.py` |
| `multiarray/nditer_*.c` | 8,477 | `_nditer.py` |
| `multiarray/datetime*.c` | 7,885 | `_datetime.py` |
| `multiarray/dragon4.c` | 3,214 | `_dragon4.py` |
| `multiarray/einsum.cpp` | 1,179 | `_einsum.py` |
| `umath/string_ufuncs.cpp`, `stringdtype_ufuncs.cpp` | 5,277 | `_strings.py` |

## 4. 설계

### 4.1 패키지 구조

원본의 모듈 경로를 그대로 따라간다. `numpy.lib.stride_tricks`는 `numerus.lib.stride_tricks`가 된다. 원본의 파이썬 파일을 최소 수정으로 가져올 수 있고, 이후 버전을 따라갈 때 diff를 바로 비교할 수 있다.

```
src/numerus/
├── __init__.py        공개 네임스페이스
├── _core/             C로 된 부분의 포팅 + 원본 _core의 파이썬 코드
│   ├── _multiarray_umath.py   원본 C 모듈과 같은 이름의 진입점
│   ├── _storage.py    버퍼, 스트라이드 계산
│   └── _kernels/      dtype별 내부 루프
├── lib/  linalg/  fft/  random/  ma/  polynomial/  matrixlib/
└── testing/  typing/  _utils/
```

`_core/_multiarray_umath.py`가 원본 C 확장과 같은 이름을 내보내는 것이 핵심이다. 그 위의 파이썬 코드는 아래가 C인지 파이썬인지 알 필요가 없다.

### 4.2 저장소와 뷰

- `ndarray`는 `(버퍼, 오프셋, shape, strides, dtype, flags, base)`를 가진 파이썬 클래스다. 뷰는 버퍼를 공유하고 오프셋과 strides만 바꾼다.
- 수치 데이터는 바이트 버퍼와 `memoryview.cast()`로 다룬다. `mmap`, `bytes`, `array.array` 등 버퍼를 지원하는 객체는 복사 없이 감쌀 수 있다.
- `memoryview`는 다차원 슬라이싱을 지원하지 않는다(3.15에서도 `NotImplementedError`). 항상 1차원으로 캐스팅하고 strides 계산은 직접 한다.
- 객체 배열은 파이썬 리스트에 담는다. 구조화 dtype, 정렬되지 않은 데이터, 바이트 순서가 다른 데이터는 `struct`로 읽고 쓴다.
- 메모리도 이유다. `float64` 20만 개가 `array.array`로는 1.7 MB, 파이썬 리스트와 float 객체로는 약 6.4 MB였다. RAM이 작은 기기에서는 이 차이가 크다.

### 4.3 파이썬 버전별 차이

직접 실행해 확인한 결과다(3.13.5, 3.14.7, 3.15.3).

| 기능 | 3.13 | 3.14 | 3.15 | 대응 |
|---|---|---|---|---|
| `memoryview`의 `float16` (`e`) | 됨 | 됨 | 됨 | 공통 사용 |
| `array.array`의 `float16` (`e`) | 안 됨 | 안 됨 | 됨 | `memoryview` 경로로 통일 |
| `memoryview`의 복소수 (`Zf`, `Zd`) | 안 됨 | 안 됨 | 됨 | 3.13, 3.14에서는 실수 두 개로 나눠 처리 |
| `math.fma`, `math.sumprod`, `math.cbrt` | 됨 | 됨 | 됨 | 공통 사용 |
| `math.signbit`, `math.fmax`, `math.isnormal` | 안 됨 | 안 됨 | 됨 | `_compat.py`에 대체 구현 |
| `lazy import` 문법 | 문법 오류 | 문법 오류 | 됨 | 쓰지 않음 |
| `__lazy_modules__` | 무시됨 | 무시됨 | 됨 | 이 방식으로 지연 임포트 |

3.15 전용 문법은 3.13에서 파일 전체를 읽지 못하게 만들므로 쓰지 않는다. 버전 차이는 `_compat.py` 한 곳에 모은다.

### 4.4 ufunc과 내부 루프

- 원본 `generate_umath.py`에 정의된 ufunc 표를 읽어 이름, 항등원, 타입 해석 규칙을 가져온다.
- 내부 루프는 `(연산, 입력 dtype, 출력 dtype)`마다 특화된 함수를 만들어 캐시한다. 원소마다 dtype을 검사하지 않는다.
- 브로드캐스팅은 바깥 반복자가 맡고, 내부 루프는 1차원 구간만 처리한다. 원본과 같은 구조다.
- 정수 오버플로는 마스킹으로 랩어라운드한다. `float32`와 `float16`의 사칙연산은 `float64`로 계산한 뒤 반올림해도 결과가 같다.
- 0으로 나누기, 오버플로, 무효 연산은 파이썬 예외 대신 IEEE 값(`inf`, `nan`)을 돌려주고 `errstate`에 따라 경고한다.

### 4.5 32비트 플랫폼

ARMv6는 32비트다. `intp`와 기본 정수형은 NumPy 2와 똑같이 플랫폼을 따르므로 ARMv6에서는 `int32`다. 64비트를 가정한 코드를 피하고, 32비트 환경 테스트를 CI에 넣는다.

### 4.6 `numpy`를 직접 임포트하는 패키지

`numerus.install_as_numpy()`를 선택 기능으로 제공한다. 호출하면 `sys.modules`에 `numpy`라는 이름으로 등록되어, 순수 파이썬으로 된 제3자 패키지를 수정 없이 쓸 수 있다. 자동으로 켜지는 일은 없고, 실제 NumPy가 이미 로드되어 있으면 거부한다. 원본 테스트를 돌릴 때도 같은 장치를 쓴다.

## 5. 성능

속도는 목표가 아니지만, 쓸 수 없을 만큼 느려서도 안 된다. 개발 PC(파이썬 3.15.3)에서 `float64` 20만 개로 잰 기초 수치다.

| 방법 | 원소당 시간 |
|---|---:|
| `array.array` 인덱스 루프로 덧셈 | 89 ns |
| `memoryview` 인덱스 루프로 덧셈 | 100 ns |
| 리스트 컴프리헨션 → `array.array` | 104 ns |
| `map(operator.add)` → `array.array` | 120 ns |
| `map(operator.add)` 리스트 → 리스트 | 55 ns |
| `sum()` | 10 ns |
| `math.sumprod()` | 29 ns |
| `array.array` 연속 슬라이스 복사 | 1.8 ns |

여기서 얻은 방침은 다음과 같다.

- 복사, 슬라이스, 채우기는 버퍼 슬라이스 대입으로 처리한다. 원소별 루프보다 수십 배 빠르다.
- 내적과 행렬 곱은 `math.sumprod`를 후보로 둔다. 200×200 행렬 곱이 약 0.15초였다. 단, `sumprod`는 정밀도를 높여 계산하므로 NumPy와 끝자리가 달라질 수 있다. 채택 전에 원본 테스트로 확인한다.
- "`map`이 항상 빠르다" 같은 통념은 이 측정에서 맞지 않았다. 최적화는 벤치마크로 확인한 것만 넣는다.
- ARMv6 수치는 아직 없다. 0단계에서 실제 기기나 에뮬레이션으로 재고 이 표에 추가한다.

임포트 시간도 관리한다. `linalg`, `fft`, `random`, `ma`, `polynomial`은 처음 쓸 때 불러온다.

## 6. 검증

1. **원본 테스트 이식.** NumPy의 테스트를 옮겨 실행한다. 실패를 숨기지 않고 `xfail` 목록 파일로 관리하며, 목록의 길이가 곧 남은 일이다.
2. **실제 NumPy와 비교.** 개발 환경에만 NumPy 2.5.5를 설치하고, 무작위 입력으로 두 구현의 값, dtype, shape, strides, 예외를 비교한다.
3. **정답 파일.** 비교 결과를 데이터 파일로 저장해 NumPy를 설치할 수 없는 ARMv6에서도 같은 검사를 한다.
4. **API 목록 검사.** 공개 이름과 시그니처를 원본과 자동으로 비교해 빠진 것을 찾는다.
5. **CI 환경.** 파이썬 3.13, 3.14, 3.15 × Linux, Windows, macOS. ARMv6는 `arm32v6/python` 이미지를 QEMU로 돌린다(3.15 이미지가 있는 것을 확인).
6. **순수성 검사.** 휠에 컴파일된 파일이 없는지, 런타임 의존성이 비어 있는지 CI에서 확인한다.

호환률은 "통과한 원본 테스트 / 대상 원본 테스트(`f2py`와 C API 테스트 제외)"로 계산해 릴리스마다 공개한다.

## 7. 단계

각 단계는 완료 조건을 모두 만족해야 끝난 것으로 본다.

### 0단계: 기반
- [x] 저장소, 라이선스, 패키지 뼈대, 계획서
- [ ] CI, 테스트 이식 도구, NumPy 비교 도구, API 목록 검사
- [ ] ARMv6 환경에서 기초 성능 측정
- **완료 조건:** 세 파이썬 버전과 ARMv6에서 CI가 돌고, 호환률이 자동으로 계산된다.

### 1단계: 배열 핵심 (0.1)
- [ ] dtype과 스칼라 타입 (`bool`, 정수, 실수, 복소수, `object`)
- [ ] `ndarray` 저장소, 뷰, 플래그, 생성 함수
- [ ] 기본·고급 인덱싱, 브로드캐스팅, 캐스팅과 타입 승격
- [ ] ufunc 엔진과 사칙·비교·논리 연산, `reduce`/`accumulate`/`at`/`outer`
- [ ] 배열과 스칼라 출력
- **완료 조건:** `test_indexing`, `test_dtype`, `test_nep50_promotions`, `test_arrayprint`의 대상 항목이 통과한다.

### 2단계: PyAilurus를 받칠 만큼 (0.2)
- [ ] `datetime64`, `timedelta64`, `datetime_data`, 영업일 함수
- [ ] 정렬과 탐색: `argsort`, `lexsort`, `searchsorted`, `unique`, `partition`
- [ ] 나머지 ufunc, 축소 연산, `nan*` 함수, `errstate`
- [ ] `ndarray` 서브클래싱, `__array_ufunc__`, `__array_function__`
- [ ] `default_rng`, `RandomState`의 기본 기능
- **완료 조건:** 테스트를 뺀 pandas 3.1.2 코드가 쓰는 `np.*` 이름 전부가 존재하고 해당 테스트가 통과한다. 이 시점부터 PyAilurus가 본격적으로 진행된다.

### 3단계: 파이썬 계층 (0.3)
- [ ] `lib`, `ma`, `polynomial`, `matrixlib`, `testing`, `typing` 이식
- [ ] `.npy`/`.npz`, `loadtxt`/`genfromtxt`, `memmap`
- **완료 조건:** 각 패키지의 원본 테스트가 통과하고, 실제 NumPy와 파일을 서로 읽는다.

### 4단계: 나머지 `_core` (0.4)
- [ ] 문자열 dtype, `StringDType`, `numerus.strings`, `numerus.char`
- [ ] 구조화 배열, `recarray`
- [ ] `nditer`, `einsum`, 버퍼 프로토콜, `array_api` 관련 함수
- **완료 조건:** C API 테스트를 뺀 `_core` 테스트가 통과한다.

### 5단계: 수치 계산 (0.5)
- [ ] `linalg`: LU, Cholesky, QR, 고유값, SVD, 최소제곱 (`lapack_lite` 기반)
- [ ] `fft`: pocketfft 포팅
- [ ] `random`: PCG64, MT19937, Philox, SFC64와 모든 분포
- **완료 조건:** 세 패키지의 원본 테스트가 통과하고, 난수가 NumPy와 비트 단위로 같다.

### 6단계: 1.0
- [ ] 벤치마크 기반 최적화, ARMv6 메모리와 임포트 시간 점검
- [ ] 남은 `xfail` 정리, 사용자 문서, 차이점 목록
- **완료 조건:** 대상 원본 테스트의 `xfail`이 비어 있거나, 남은 항목마다 불가능한 이유가 문서에 있다.

## 8. 라이선스

NumPy의 BSD-3-Clause를 따른다. 원본 저작권 고지는 그대로 두고 `HY Project (PPP division)`를 함께 적는다. 옮긴 파일에는 다음 머리말을 넣는다.

```python
# Ported from numpy/_core/src/multiarray/mapping.c (NumPy v2.5.5)
# Copyright (c) 2005-2025, NumPy Developers.
# Copyright (c) 2026, HY Project (PPP division).
# SPDX-License-Identifier: BSD-3-Clause
```

NumPy 안에는 라이선스가 따로 있는 코드도 있다. 해당 코드를 옮기는 커밋에서 라이선스 파일을 `LICENSES/`에 추가하고 `pyproject.toml`의 SPDX 표기를 갱신한다.

| 구성 요소 | 라이선스 | 단계 |
|---|---|---|
| dragon4 (실수 출력) | MIT | 1 |
| `ma` | BSD-3-Clause (별도 저작권자) | 3 |
| `lapack_lite` | BSD-3-Clause (테네시 대학교 등) | 5 |
| pocketfft | BSD-3-Clause | 5 |
| `random` 전체와 분포 | BSD-3-Clause, NCSA, MIT | 2, 5 |
| PCG64, SFC64 | MIT | 2, 5 |
| SplitMix64 | CC0-1.0 | 5 |
| MT19937, Philox | BSD-3-Clause, MIT | 2, 5 |

SVML, Highway, x86-simd-sort, libdivide, pythoncapi-compat는 C와 SIMD 전용이라 옮기지 않는다. PyNumerus는 NumPy 프로젝트의 공식 배포물이 아니며, README에 이를 밝힌다.

## 9. 버전과 원본 추적

- 1.0 전까지는 `0.x`로 배포하고, 대상 NumPy 버전은 `numerus.__numpy_version__`으로 알린다.
- 기준은 `v2.5.5`로 고정한다. 새 NumPy 버전은 단계가 끝났을 때 원본 diff를 검토해 한꺼번에 올린다.
- 파이썬은 3.15를 기준으로 개발하고 3.13과 3.14를 계속 지원한다. 새 파이썬 버전은 CI에 추가해 미리 확인한다.

## 10. 위험과 결정할 일

| 항목 | 내용 | 대응 |
|---|---|---|
| **임포트명 충돌** | PyPI에 `numerus`라는 다른 패키지(0.1.0, 2017년)가 있고 똑같이 `numerus/` 폴더를 설치한다. 둘을 함께 설치하면 파일이 덮어써진다. `pynumerus`라는 배포 이름 자체는 비어 있다. | README에 경고를 적는다. 필요하면 원저자에게 이름 양도를 문의한다. |
| PyPI 이름 선점 | `pynumerus`는 2026-12-23 현재 비어 있지만 예약된 상태는 아니다. | 0.1을 되도록 일찍 배포한다. |
| 속도 | 원소당 약 100 ns라 큰 배열 연산은 NumPy보다 훨씬 느리다. | 용도를 README에 밝히고 원소별 루프를 줄인다. |
| 끝자리 차이 | 초월함수와 선형대수는 비트 단위로 같을 수 없다. | 2절의 기준으로 판정한다. |
| `__version__` | 제3자 코드가 `np.__version__`을 보고 분기한다. | 1.0부터 대상 NumPy 버전을 돌려줄지 6단계 전에 정한다. |

## 11. 후속 프로젝트

SciPy와 Matplotlib의 순수 파이썬판을 같은 조직에서 만든다. **PyNumerus와 PyAilurus가 모두 완성(1.0)된 뒤에 시작한다.** 둘 다 PyNumerus에 의존하고 PyAilurus의 `Series`와 `DataFrame`을 입력으로 받을 수 있게 한다.

| 이름 | 원본 | 임포트 | 확인할 일 |
|---|---|---|---|
| PyScientia | SciPy | `import scientia as sp` | `pyscientia`, `scientia` 모두 PyPI에서 비어 있음 |
| PyDiagramma | Matplotlib | `import diagramma.pyplot as plt` | `pydiagramma`, `diagramma` 모두 PyPI에서 비어 있음 |

(PyPI 확인일: 2026-12-23)

지금 단계에서는 저장소를 만들지 않는다. 다만 PyNumerus 1.0의 범위를 정할 때 두 프로젝트가 쓸 `linalg`, `fft`, `random`, 버퍼 프로토콜, `__array_ufunc__`가 빠지지 않게 한다. Matplotlib은 NumPy 말고도 `contourpy`, `kiwisolver`, `pillow`처럼 컴파일된 패키지에 의존하므로, 이들을 어떻게 대체할지는 PyDiagramma 계획서에서 정한다.
