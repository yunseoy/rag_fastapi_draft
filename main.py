# pip install --upgrade fastapi uvicorn jinja2 pydantic langchain langchain-core langchain-community langchain-ollama langchain-text-splitters faiss-cpu

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import uvicorn

from langchain_core.documents import Document
from langchain_text_splitters import CharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_ollama import OllamaEmbeddings, OllamaLLM

# 💡 최신 LCEL(LangChain Expression Language) 모듈 임포트
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

class ChatRequest(BaseModel):
    message: str

# ==========================================
# RAG 시스템 초기화 (LCEL 최신 문법)
# ==========================================
print("로컬 벡터 DB 및 LLM을 초기화하는 중입니다. 잠시만 기다려주세요...")

texts = [
    "파이썬은 인기 있는 프로그래밍 언어입니다.",
    "딥러닝 모델은 대규모 데이터를 학습하여 패턴을 인식합니다.",
    "RAG 모델은 검색과 생성 방식을 결합한 NLP 모델입니다."
]
documents = [Document(page_content=txt) for txt in texts]
text_splitter = CharacterTextSplitter(chunk_size=100, chunk_overlap=5)
split_docs = text_splitter.split_documents(documents)

# 임베딩 및 벡터 DB 설정
embedding = OllamaEmbeddings(model="nomic-embed-text")
vectordb = FAISS.from_documents(split_docs, embedding)

# LLM 및 Retriever 설정
llm = OllamaLLM(model="gemma4:e2b")
retriever = vectordb.as_retriever()

# 문서 내용만 텍스트로 예쁘게 합쳐주는 함수
def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)

# 💡 프롬프트 세팅
prompt = ChatPromptTemplate.from_template(
    "다음 제공된 문맥(Context)을 바탕으로 질문에 답하세요.\n\n문맥: {context}\n\n질문: {question}"
)
rag_chain = (
    {"context": retriever | format_docs, "question": RunnablePassthrough()}
    | prompt
    | llm
    | StrOutputParser() # 결과를 깔끔한 텍스트로 바로 뽑아줍니다.
)

print("RAG 시스템 초기화 완료!")
# ==========================================

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse(request=request, name="index.html")

@app.get("/rag", response_class=HTMLResponse)
async def read_rag(request: Request):
    return templates.TemplateResponse(request=request, name="rag_chat.html")

@app.post("/api/chat")
async def chat_endpoint(request: ChatRequest):
    try:
        # LCEL 체인은 입력한 문자열 그대로 처리하고, 정답 텍스트를 바로 뱉어냅니다.
        answer = rag_chain.invoke(request.message)
        return {"answer": answer}
        
    except Exception as e:
        return {"answer": f"서버 오류가 발생했습니다: {str(e)}"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)