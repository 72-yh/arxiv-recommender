# Paper Recommender: arXiv 메타데이터 기반 논문 추천 시스템

> 이 프로젝트는 [arXiv](https://arxiv.org/)와 제휴하거나 arXiv의 보증을 받은
> 서비스가 아닙니다. arXiv가 제공하는 공개 상호운용성 인터페이스를 사용합니다.

## 프로젝트 개요

새로운 연구 주제를 공부하려면 이미 알고 있는 논문 한 편에서 출발해 관련 연구를
계속 찾아가야 합니다. 하지만 아직 저널에 정식 등록되지 않은 논문까지
살펴보려면 arXiv를 직접 검색해야 하고, 키워드만으로는 내가 읽은 논문과 실제로
가까운 연구를 찾기 어렵습니다.

[Paper Recommender](https://paper-recommender-72yh.fly.dev/)는 이 문제를 줄이기
위해 만든 웹 서비스입니다. 사용자가 arXiv 논문 URL 하나를 입력하면 내용이
비슷한 논문 10편을 추천합니다. 필요하다면 카테고리와 날짜 범위를 함께 지정할 수
있습니다.

이 프로젝트의 문제 정의와 핵심 기술 방향은 직접 설계했습니다. 언어 모델로
논문 메타데이터를 벡터화해 유사 논문을 추천하는 아이디어를 세우고, 제한된
비용 안에서 운영하기 위해 차원 축소와 양자화를 비교하는 실험 방향을
제시했습니다.

구현 과정에서는 개발 에이전트인
[Codex](https://openai.com/index/introducing-the-codex-app/)를 활용했습니다.
Codex와 협업해 백엔드 API, 메타데이터 수집·저장 파이프라인, 벡터 검색 경로,
프론트엔드 UI, Fly.io 배포·운영 구성을 구현하고 검증했습니다.

추천 품질을 유지하면서 저장 공간과 운영 비용을 줄이는 것은 프로젝트 전반의
중요한 제약이었습니다. 이 제약은 300만 편 규모의 논문을 다루는 과정에서 압축과
검색 최적화 실험으로 이어졌습니다.

## 추천 시스템 설계

기본 아이디어는 단순합니다. 언어 모델이 논문의 메타데이터를 숫자 벡터로 바꾸고,
입력 논문의 벡터와 가까운 논문을 찾습니다.

```mermaid
flowchart LR
    A["arXiv URL 입력"] --> B["arxiv_id 추출"]
    B --> C["입력 논문의 저장된 벡터 조회"]
    C --> D["가까운 IVF cluster 선택"]
    D --> E["int8 벡터 유사도 계산"]
    F["SQLite 카테고리·날짜 필터"] --> E
    E --> G["입력 논문 제외"]
    G --> H["상위 10편 반환"]
```

**벡터(vector)** 는 논문의 의미를 숫자 좌표로 표현한 것입니다.
**임베딩(embedding)** 은 언어 모델이 텍스트를 이 좌표로 바꾸는 과정입니다.
내용이 비슷한 논문은 숫자 공간에서도 가까운 위치에 놓이므로, 벡터 간 거리를
계산해 관련 논문을 추천할 수 있습니다.

서비스는 PDF 전문 대신 다음 메타데이터만 임베딩합니다.

```text
title + abstract + categories
```

PDF 전체를 수집하고 파싱하면 저장 공간과 처리 비용이 크게 늘어납니다. 이
서비스의 목표는 논문 안의 문장을 검색하거나 질문에 답하는 것이 아니라, 비슷한
논문을 찾는 것입니다. 제목, 초록, 카테고리는 이 목적에 필요한 핵심 정보를
비교적 작게 제공합니다.

### 추천 결과 링크

추천 결과에는 유사도와 `Open on arXiv` 링크가 표시됩니다. 입력한 논문 자신은
결과에서 제외합니다. 운영 서버는 별도의 `abstract preview`를 가져오거나
캐시하지 않습니다. 사용자는 공식 arXiv 페이지에서 초록과 PDF를 확인할 수
있습니다.

## 메타데이터 수집과 갱신

arXiv 메타데이터는 **OAI-PMH**(Open Archives Initiative Protocol for Metadata
Harvesting) 인터페이스로 수집합니다. OAI-PMH는 논문 저장소가 메타데이터 목록과
변경 시점을 제공하는 표준 방식입니다.

증분 갱신 기준은 논문 작성일이나 출판일이 아닙니다. arXiv OAI-PMH가 제공하는
`oai_datestamp`를 사용합니다. 이것은 저장소에서 record가 변경된 시각입니다.

```mermaid
flowchart LR
    A["마지막 성공 oai_datestamp"] --> B["이후 record만 요청"]
    B --> C{"record 종류"}
    C -->|"신규"| D["새 벡터 생성"]
    C -->|"수정"| E{"title·abstract·categories 변경?"}
    E -->|"예"| D
    E -->|"아니오"| F["datestamp만 갱신"]
    C -->|"삭제"| G["추천 대상에서 제거"]
```

논문마다 최신 벡터 하나만 유지하며 과거 벡터는 저장하지 않습니다. 수정 record가
도착하더라도 `title`, `abstract`, `categories`가 그대로라면 재임베딩하지
않습니다. 삭제 record는 추천 결과에서 제외합니다. 최초 전체 구축과 큰 catch-up
작업은 중간 저장 지점부터 재개할 수 있습니다.

## 임베딩 모델 선택

임베딩 모델은 `BAAI/bge-small-en-v1.5`
([Hugging Face](https://huggingface.co/BAAI/bge-small-en-v1.5))를 사용합니다.
문장의 의미를 비교하는 데 사용할 수 있는 sentence-transformers 계열 모델이며,
작은 크기와 검색 품질 사이의 균형을 고려했습니다.

초기 전체 임베딩과 큰 갱신 작업은 로컬 NVIDIA GPU에서 수행합니다. Fly.io 운영
Machine에는 GPU가 없습니다. 운영 서버는 이미 계산된 벡터를 읽고 유사도만
계산하므로 저비용 CPU 서버로 충분합니다.

```text
큰 일회성 계산: 로컬 GPU
반복되는 추천 요청: Fly.io CPU Machine
```

## 규모 확장에서 발생한 문제

기본 추천기는 작은 데이터에서는 단순하게 동작합니다. 하지만 arXiv 메타데이터를
300만 편 규모로 확장하자 두 가지 병목이 나타났습니다.

1. 벡터를 그대로 저장하면 작은 Fly.io volume에 넣기 어렵습니다.
2. 모든 벡터를 요청마다 확인하면 가장 작은 CPU Machine에서 검색에 약 60~70초가
   걸립니다.

이 문제를 해결하기 위해 저장 형식과 검색 경로를 각각 실험했습니다.

## 저장 공간 최적화

압축 방법은 파일 크기만으로 결정하지 않았습니다. 원본 검색 결과를 얼마나 잘
보존하는지 **recall@10**으로 비교했습니다. recall@10은 원본 검색 결과 상위
10개 가운데 압축 인덱스가 얼마나 많이 재현했는지 나타냅니다. 1.0에 가까울수록
원본과 비슷합니다.

### 1. PCA 차원 축소

**PCA**(Principal Component Analysis)는 많은 숫자 축 가운데 데이터 변화를 잘
설명하는 축을 골라 차원을 줄이는 방법입니다. 384차원 벡터를 더 짧게 만들면
용량을 크게 줄일 수 있습니다.

10,000개 벡터로 측정한 결과입니다.

| 방식 | recall@10 | 원본 대비 크기 |
| --- | ---: | ---: |
| PCA 64차원 + int8 | 0.6176 | 4.40% |
| PCA 128차원 + int8 | 0.7161 | 8.64% |
| PCA 192차원 + int8 | 0.7598 | 12.89% |
| PCA 256차원 + int8 | 0.7800 | 17.12% |

파일은 작아졌지만 추천 품질 저하가 컸습니다. OPQ처럼 회전 변환을 추가하는
방법도 후보였지만, 차원을 줄이지 않고 양자화만 적용하는 방식이 더 좋은 결과를
보였습니다.

### 2. full-dimension int8 quantization

**int8 quantization**은 32-bit 부동소수점으로 저장하던 벡터 값을 8-bit 정수로
줄여 저장하는 방식입니다. 차원 수는 유지하되 각 숫자가 차지하는 공간을
줄입니다.

| 평가 규모 | 방식 | recall@10 | 원본 대비 크기 |
| --- | --- | ---: | ---: |
| 10,000개 | full-dimension int8 | 0.9929 | 22.86% |
| 1,000,000개 | full-dimension int8 | 0.9913 | 22.03% |
| 3,058,361개 daily artifact | full-dimension int8 | 0.9910 | 25.65% |

PCA보다 파일은 조금 크지만 원본 검색 결과를 훨씬 잘 보존했습니다. 운영
인덱스에는 full-dimension int8을 사용합니다.

### 3. Autoencoder를 도입하지 않은 이유

**Autoencoder**는 신경망을 학습시켜 벡터를 더 작은 표현으로 압축하고 다시
복원하는 방법입니다. 데이터에 맞춘 압축을 학습할 수 있다는 장점이 있습니다.

하지만 별도의 모델 학습, 하이퍼파라미터 탐색, recall 평가, 모델 파일 배포,
향후 재학습 정책까지 관리해야 합니다. 제한된 유지보수 예산에서는 검증된 int8
방식보다 복잡성을 늘릴 이유가 충분하지 않았습니다.

## 검색 속도 최적화

### 1. mmap: 큰 파일을 한 번에 풀지 않기

**mmap**(memory-mapped file)은 큰 파일을 프로그램 시작 시 전부 메모리에
복사하지 않고, 운영체제가 필요한 부분을 메모리처럼 읽게 하는 방식입니다.

1M 인덱스의 로컬 측정에서 압축 `.npz` 파일은 로드에 3.079초가 걸렸고,
`mmap` 형식은 0.002초가 걸렸습니다. 작은 RAM 서버의 시작 비용을 줄이기 위해
`int8_mmap` 형식을 도입했습니다.

### 2. IVF: 가까운 묶음부터 찾기

**IVF**(Inverted File Index)는 벡터를 여러 cluster로 나누고 검색할 때 가까운
cluster만 조사하는 방법입니다. 도서관의 모든 책을 한 권씩 확인하지 않고 관련
서가부터 확인하는 것에 가깝습니다.

이 프로젝트는 512개 cluster를 사용합니다. 검색 시 가까운 cluster를 고른 뒤,
그 안의 int8 벡터를 cosine similarity로 다시 정렬합니다. 3M 로컬 평가에서
exact `int8_mmap` 검색 대비 recall@10 `0.9920`을 유지했습니다. 운영 환경의
필터 없는 추천은 60~70초 수준에서 0.572초까지 줄었습니다.

### 3. 필터 검색 병목 개선

카테고리 필터가 있는 요청은 처음에 8.405초가 걸렸습니다. cluster마다 반복하던
후보 포함 여부 검사를 한 번의 dense lookup으로 바꾸자 1.880초로 줄었습니다.
서버를 추가하지 않고 데이터 조회 순서를 바꾼 결과입니다.

### 4. FAISS와 USearch를 바로 배포하지 않은 이유

FAISS와 USearch는 벡터 검색에 널리 쓰이는 ANN(Approximate Nearest Neighbor,
근사 최근접 이웃) 라이브러리입니다. USearch도 로컬에서 평가했습니다.

| 방식 | 평가 규모 | recall@10 | 비고 |
| --- | ---: | ---: | --- |
| USearch f16 | 50,000개 | 0.9980 | 빠르지만 3M 예상 파일 크기가 큼 |
| USearch i8 | 50,000개 | 0.9130 | 작지만 recall 저하가 큼 |

USearch f16은 빠르지만 기존 파일과 함께 5GB volume에 넣기 어렵고, USearch i8은
품질 저하가 컸습니다. FAISS와 USearch는 미래 후보로 남겼고, 운영에는 직접 만든
`ivf_int8_mmap` 경로를 사용합니다.

## 배포 구조와 검증 결과

운영 구조는 예상 트래픽에 맞춰 작게 유지했습니다.

```mermaid
flowchart LR
    A["로컬 NVIDIA GPU PC"] -->|"검증된 SQLite + mmap artifact"| B["Fly.io 5GB volume"]
    B --> C["shared-cpu-1x Machine<br/>1GB RAM"]
    C --> D["FastAPI"]
    D --> E["English web UI"]
```

2026-05-29 OAI datestamp 기준 3,058,361편을 반영한 운영 스냅샷입니다.

| 항목 | 검증된 값 |
| --- | --- |
| 사용자 입력 | arXiv URL, 선택적 카테고리·날짜 필터 |
| 사용자 출력 | 유사 논문 10편, 유사도, 공식 arXiv 링크 |
| 임베딩 입력 | 최신 `title + abstract + categories` |
| 벡터 정책 | 활성 논문마다 최신 벡터 1개만 유지 |
| 운영 검색 인덱스 | `ivf_int8_mmap` |
| 운영 서버 | Fly.io `shared-cpu-1x`, 1GB RAM, 5GB volume |
| 운영 서버의 GPU | 없음 |

검증된 운영 환경에서 `0704.0004` 논문을 기준으로 측정했습니다.

| 요청 | 결과 수 | 응답 시간 |
| --- | ---: | ---: |
| 필터 없는 추천 | 10 | 0.787초 |
| `cs.CL + cs.LG` 카테고리 필터 추천 | 10 | 2.322초 |

첫 요청은 정지된 Machine을 깨우고 인덱스를 처음 읽어야 하므로 더 오래 걸릴 수
있습니다. 운영 artifact는 DB와 인덱스를 합쳐 `3,775,515,858` bytes였습니다.
당시 4GB volume에서 추출 후 여유 공간은 약 177MiB였고, 2026-06-02에 기존
volume을 5GB로 확장했습니다. 새 Machine이나 volume은 만들지 않았습니다.

### 검색 화면

![Paper Recommender 검색 화면](docs/portfolio/screenshots/01-home-desktop.png)

### 카테고리 필터를 적용한 추천 결과

![Paper Recommender 추천 결과](docs/portfolio/screenshots/02-filtered-results-desktop.png)

### 모바일 결과 화면

![Paper Recommender 모바일 결과](docs/portfolio/screenshots/04-filtered-results-mobile.png)

## 폴더 구조

```text
src/paper_recommender/   # API, 추천 로직, 저장소, 벡터 검색
scripts/                 # 인덱싱, 압축, 평가, 배포 검증 도구
docs/                    # 운영 기록, 평가 결과, 포트폴리오 스크린샷
tests/                   # 회귀 테스트와 문서 계약 테스트
Dockerfile               # API 컨테이너 이미지
docker-compose.yml       # 로컬 컨테이너 검증
fly.toml                 # 저비용 Fly.io 배포 설정
```

주요 파일의 역할은 다음과 같습니다.

| 파일 | 역할 |
| --- | --- |
| `src/paper_recommender/app.py` | FastAPI 엔드포인트와 정적 UI 제공 |
| `src/paper_recommender/index_builder.py` | OAI record를 DB와 벡터 인덱스에 반영 |
| `src/paper_recommender/compressed_vector_store.py` | int8, mmap, IVF 검색 구현 |
| `scripts/run_daily_update.py` | 로컬 증분 갱신 orchestration |
| `scripts/preflight_artifacts.py` | 업로드 전 artifact 정합성과 예상 용량 검사 |

## 한계와 다음 개선안

이 프로젝트는 저비용 포트폴리오 서비스입니다. 추천 품질을 유지하는 범위에서
구조를 단순하게 유지했습니다.

### 1. 운영 반영은 아직 완전한 증분 배포가 아니다

로컬 수집과 임베딩은 증분 방식입니다. 하지만 Fly.io에 반영할 때는 검토한
artifact를 수동으로 교체합니다. 벡터가 바뀌면 `codes.npy`와 cluster 순서로
재배열한 파일도 달라지므로 현재 방식에서는 큰 파일을 다시 올려야 합니다.

실제 대규모 서비스로 확장한다면 다음 구조를 고려할 수 있습니다.

```text
base index
+ delta segment
+ tombstone
+ periodic compaction
```

- **delta segment**: 새 벡터와 수정 벡터만 담는 작은 추가 인덱스
- **tombstone**: 삭제된 논문을 즉시 검색에서 제외하기 위한 삭제 표식
- **compaction**: 쌓인 작은 segment를 주기적으로 합치는 작업

이 구조를 사용하면 매일 전체 artifact를 교체하지 않고 변경분만 업로드할 수
있습니다. 예상 사용자 수와 유지보수 비용을 고려해 이번 범위에서는 구현하지
않았습니다.

### 2. Autoencoder 압축은 연구 과제로 남겼다

Autoencoder를 사용하면 더 작은 벡터 표현을 학습할 가능성이 있습니다. 하지만
압축 모델 자체의 학습·배포·버전 관리가 추가됩니다. 제한된 예산에서는 PCA와
int8 실험으로 품질과 용량의 관계를 먼저 검증하고, 단순한 int8 경로를 운영하는
편이 적절했습니다.

### 3. volume에는 비용이 남는다

Machine은 idle 상태에서 정지하지만 volume은 유지되는 동안 과금됩니다. Fly.io
공개 단가 기준 5GB volume은 월 `$0.75`입니다. 계정별 크레딧 적용 여부와 실제
청구액은 Fly Dashboard의 Billing 화면에서 확인해야 합니다.

## 실행 및 재현

서술 흐름과 운영 절차를 분리하기 위해 실행 명령을 이 절에 모았습니다. 더 자세한
절차는 [Fly.io 저비용 배포 runbook](docs/deployment/fly-low-cost.md)에서 확인할
수 있습니다.

### 로컬 Daily Update

로컬 증분 갱신은 다음 명령으로 실행합니다.

```powershell
.\.venv\Scripts\python.exe scripts\run_daily_update.py `
  --db-path data\paper_recommender_1m.db `
  --exact-index-path data\vectors_1m.npz `
  --serving-index-path data\vectors_1m_int8_mmap `
  --device cuda `
  --embedding-batch-size 512 `
  --checkpoint-every-records 10000 `
  --request-delay-seconds 3 `
  --fetch-retries 10 `
  --min-indexed-papers 3000000 `
  --target-indexed-papers 3000000 `
  --max-volume-gb 5
```

이 wrapper는 OAI 증분 동기화, 변경 논문 임베딩, `int8_mmap` 재생성, IVF 재생성,
용량 사전 검사를 순서대로 수행합니다. Fly.io 업로드와 `fly deploy`는 자동으로
실행하지 않습니다.

### Container Deployment 재현

Docker Compose로 로컬 컨테이너를 실행할 수 있습니다.

```powershell
docker compose up --build
.\.venv\Scripts\python.exe scripts\verify_container_deployment.py
```

Docker healthcheck는 컨테이너 내부에서 `/health`를 확인합니다. Compose project
name은 `paper_recommender`로 고정했습니다.

### artifact 사전 검사

```powershell
.\.venv\Scripts\python.exe scripts\preflight_artifacts.py `
  --db-path data/paper_recommender_1m.db `
  --index-path data/vectors_1m_int8_mmap `
  --index-kind ivf_int8_mmap `
  --min-indexed-papers 3000000
```

### artifact 변환과 IVF 평가

```text
scripts\convert_int8_mmap.py
scripts\build_ivf_int8_index.py
scripts\evaluate_ivf_int8_index.py
```

기본 파일과 serving mode는 다음과 같습니다.

```text
data/paper_recommender_1m.db
data/vectors_1m_int8.npz
PAPER_RECOMMENDER_INDEX_KIND=int8_mmap
PAPER_RECOMMENDER_INDEX_KIND=ivf_int8_mmap
```

### 운영 smoke test

```powershell
.\.venv\Scripts\python.exe scripts\smoke_deployment.py `
  --base-url https://paper-recommender-72yh.fly.dev `
  --query-url https://arxiv.org/abs/0704.0004 `
  --expected-index-kind ivf_int8_mmap `
  --min-indexed-papers 3000000 `
  --timeout-seconds 180
```

### 로컬 테스트

```powershell
.\.venv\Scripts\python.exe -m pytest -v
.\.venv\Scripts\python.exe -m ruff check .
```

### 상세 문서

- [포트폴리오 case study](docs/portfolio/case-study.md)
- [현재 운영 상태](docs/operations/current-state.md)
- [Fly.io 저비용 배포 runbook](docs/deployment/fly-low-cost.md)
- [압축 평가 기록](docs/evaluations/compression-runs.md)
- [초기 설계 문서](docs/superpowers/specs/2026-05-18-paper-recommender-design.md)
