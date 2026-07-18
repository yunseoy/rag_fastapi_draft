# 제품 요구사항 정의서 (PRD) - RAG FastAPI Draft

본 문서는 FastAPI와 LangChain, Ollama 기반의 로컬 RAG(Retrieval-Augmented Generation) 웹 애플리케이션의 제품 요구사항을 정의합니다.

---

## 1. 프로젝트 개요 (Overview)
- **프로젝트명**: RAG FastAPI Draft
- **목적**: 로컬 환경에서 실행되는 LLM(gemma4:e2b) 및 임베딩 모델(Nomic Embed)을 활용하여 사용자가 질문한 내용에 대해 내부 지식 데이터베이스(VectorDB)를 참조하여 답변하는 초경량 RAG 웹 서비스 프로토타입 구현.
- **주요 가치**: 외부 API 호출 없이 로컬 GPU/CPU 자원만을 활용하여 데이터를 안전하게 보호하며 검색 기반 생성 서비스를 제공.

---

## 2. 주요 기능 요구사항 (Features)

### 2.1. 웹 인터페이스 (Web Interface)
- **홈 화면 (`/`)**: 
  - 웹 서비스 접속 시 첫 페이지로, RAG 채팅 시스템에 대한 안내 문구와 진입 버튼을 제공.
- **채팅 화면 (`/rag`)**: 
  - 챗봇 인터페이스 형식의 레이아웃 제공.
  - 사용자가 질문을 입력하고 전송할 수 있는 입력란 및 버튼 제공.
  - 엔터(Enter) 키로도 메시지를 즉시 전송할 수 있도록 지원.
  - 이전 대화 흐름을 한눈에 볼 수 있으며, 새 대화 추가 시 자동 스크롤(Bottom Scroll) 지원.

### 2.2. 백엔드 및 RAG 파이프라인 (Backend & RAG Pipeline)
- **API 서버 (FastAPI)**:
  - 정적 파일(Static Files) 서비스 제공 (`/static`).
  - Jinja2 템플릿 엔진 연동을 통한 HTML 렌더링.
  - 비동기 채팅 API 제공 (`POST /api/chat`).
- **RAG 파이프라인 (LangChain LCEL)**:
  - **문서 분할 및 로드**: 로컬의 고정 텍스트 문서를 쪼개서 `Document` 객체로 생성.
  - **텍스트 분할기**: `CharacterTextSplitter`를 활용하여 chunk size 100, overlap 5 단위로 텍스트 분할.
  - **임베딩**: Ollama의 `nomic-embed-text` 모델을 로컬에서 구동하여 텍스트 벡터화.
  - **벡터 저장소(VectorDB)**: 메모리 기반 `FAISS` 인스턴스 구축.
  - **LLM**: Ollama의 `gemma4:e2b` 로컬 모델 활용.
  - **체인(Chain) 구성**:
    - 검색기(Retriever)를 통해 입력된 질문과 유사도가 높은 문맥(Context) 추출.
    - 프롬프트 템플릿(`ChatPromptTemplate`)을 통해 컨텍스트와 질문을 결합.
    - LLM을 호출하고 `StrOutputParser`를 사용하여 최종 텍스트 결과를 가공 및 반환.

---

## 3. 기술 스택 (Technology Stack)

| 구분 | 기술명 | 용도 및 비고 |
| :--- | :--- | :--- |
| **Backend** | FastAPI | 웹 프레임워크 및 API 제공 |
| **RAG/LLM** | LangChain | RAG 파이프라인 구축 (LCEL 최신 문법 준수) |
| **Vector DB**| FAISS (FAISS-CPU) | 경량/메모리 기반 벡터 검색 엔진 |
| **Embeddings**| Ollama (`nomic-embed-text`) | 로컬 텍스트 임베딩 모델 |
| **LLM** | Ollama (`gemma4:e2b`) | 로컬 초경량 생성형 인공지능 모델 |
| **Frontend** | HTML5, Vanilla CSS, JS (Axios) | 사용자 경험 및 비동기 서버 통신 |
| **Server** | Uvicorn | ASGI 서버 구동 |

---

## 4. 데이터 흐름 (Data Flow)

1. **사용자 요청**: 사용자가 웹 UI에서 질문을 작성 후 전송.
2. **API 수신**: FastAPI `/api/chat` 엔드포인트에서 요청 바디 수신.
3. **RAG 체인 실행**:
   - `retriever`가 VectorDB(FAISS)에서 질문과 유사한 문맥(Context) 검색.
   - 프롬프트에 문맥과 질문이 대입됨.
   - Ollama 로컬 LLM(`gemma4:e2b`)에 프롬프트 전달 후 답변 생성.
4. **결과 반환**: 생성된 텍스트 응답을 JSON 형태로 웹 UI에 반환하여 동적으로 렌더링.

---

## 5. 향후 개선 사항 및 고려사항 (Roadmap)
- **로컬 문서 업로드 지원**: 하드코딩된 텍스트 대신 사용자가 직접 PDF, TXT, DOCX 등의 문서를 업로드하여 VectorDB에 빌드할 수 있는 기능 추가.
- **채팅 이력(History) 관리**: LangChain의 `RunnableWithMessageHistory` 등을 사용하여 사용자와의 이전 대화 맥락을 기억하는 메모리 기능 구현.
- **UI/UX 고도화**: 대기 시간 표시(Loading spinner), 마크다운 응답 렌더링 지원 등 인터페이스 시각적 완성도 제고.
- **성능 최적화**: 대량 문서 로드 시 로컬 디스크 파일 시스템에 FAISS 인덱스를 영구 저장하고 불러오는 캐싱 메커니즘 개발.
