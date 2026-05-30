import os
import base64
from openai import OpenAI
from langchain_community.chat_message_histories import ChatMessageHistory
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables import RunnableWithMessageHistory
from langchain_openai import ChatOpenAI
import logging
import chromadb
import uuid


class LangChainChat:
    def __init__(self, session_id: str = "default_session"):
        self.model = ChatOpenAI(
            model=os.getenv("ALI_MODEL_PATH"),
            temperature=0.6,
            openai_api_key=os.getenv("ALI_API_KEY"),
            openai_api_base="https://dashscope.aliyuncs.com/compatible-mode/v1",
        )

        self.prompt_template = ChatPromptTemplate.from_messages([
            ("system", "你是一个乐于助人的助手。用{language}尽你所能回答所有问题。以下是可能相关的信息：{retrieved_info}"),
            MessagesPlaceholder(variable_name="chat_history"),
            ("human", "{input}")
        ])
        self.chain = self.prompt_template | self.model

        self.store = {}

        self.config = {'configurable': {'session_id': session_id}}

        self.chroma_client = chromadb.PersistentClient(path="./chroma_db")

        collection_name = "poetry_embeddings"
        try:
            self.collection = self.chroma_client.get_collection(name=collection_name)
        except chromadb.errors.InvalidCollectionException:
            self.collection = self.chroma_client.create_collection(name=collection_name)
            print(f"集合 '{collection_name}' 不存在，已成功创建。")

    def add_texts_to_vector_db(self, texts):

        existing_docs = self.collection.get(include=["documents"])["documents"]
        new_texts = [text for text in texts if text not in existing_docs]

        if new_texts:

            client = OpenAI(
                api_key=os.getenv("ALI_API_KEY"),
                base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
            )
            
            all_embeddings = []
            batch_size = 10  
            
            try:

                for i in range(0, len(new_texts), batch_size):
                    batch_texts = new_texts[i:i+batch_size]
                    print(f"处理第 {i//batch_size + 1} 批，共 {len(batch_texts)} 条文本")
                    
                    completion = client.embeddings.create(
                        model="text-embedding-v4",
                        input=batch_texts,
                        encoding_format="float"
                    )

                    all_embeddings.extend([data.embedding for data in completion.data])
                
            except Exception as e:
                print(f"生成嵌入时出错: {e}")
                import traceback
                traceback.print_exc()
                return  
            

            if all_embeddings and len(all_embeddings) == len(new_texts):
                try:

                    ids = [str(uuid.uuid4()) for _ in new_texts]
                    self.collection.add(
                        embeddings=all_embeddings,
                        documents=new_texts,
                        ids=ids
                    )
                except Exception as e:
                    print(f"添加数据到 Chroma 数据库时出错: {e}")
                    import traceback
                    traceback.print_exc()
            else:
                print("嵌入生成不完整，无法添加到数据库。")
        else:
            print("集合中已存在所有文本，无需重复添加。")

    def get_session_history(self, session_id: str) -> ChatMessageHistory:

        if session_id not in self.store:
            self.store[session_id] = ChatMessageHistory()
        return self.store[session_id]

    def init_chain_with_history(self):
        return RunnableWithMessageHistory(
            self.chain,
            self.get_session_history,
            input_messages_key="input",
            history_messages_key="chat_history"
        )

    def format_conversation_history(self, history):
        formatted_history = []
        for msg in history.messages:
            if isinstance(msg, HumanMessage):
                formatted_history.append({
                    "role": "user",
                    "type": "text",
                    "content": msg.content
                })
            elif isinstance(msg, AIMessage):
                formatted_history.append({
                    "role": "system",
                    "type": "text",
                    "content": msg.content
                })
        return {"conversation": formatted_history}

    def load_conversation_history(self, session_id: str, history_data: dict):
        history = self.get_session_history(session_id)
        for msg in history_data.get("conversation", []):
            if msg["role"] == "user":
                history.add_message(HumanMessage(content=msg["content"]))
            elif msg["role"] == "system":
                history.add_message(AIMessage(content=msg["content"]))

    def retrieve_info(self, input_text):
        client = OpenAI(
            api_key=os.getenv("ALI_API_KEY"),
            base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
        )
        try:
            completion = client.embeddings.create(
                model="text-embedding-v4",
                input=[input_text],
                encoding_format="float"
            )
            query_embedding = completion.data[0].embedding
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=2
            )
            return results['documents'][0]
        except Exception as e:
            print(f"检索信息时出错: {e}")
            import traceback
            traceback.print_exc()
            return []

    def run_chat(self, input_text: str, language: str = "中文"):
        retrieved_info = self.retrieve_info(input_text)
        retrieved_info_str = "\n".join(retrieved_info)

        session_id = self.config['configurable']['session_id']
        history = self.get_session_history(session_id)
        chain = self.init_chain_with_history()

        full_response = ""
        try:
            for chunk in chain.stream(
                {"input": input_text, "language": language, "retrieved_info": retrieved_info_str},
                config=self.config
            ):
                chunk_content = getattr(chunk, 'content', '')
                if not chunk_content:
                    continue

                full_response += chunk_content
                yield chunk_content

            history.add_message(AIMessage(content=full_response))
        except Exception as e:
            print(f"处理错误: {str(e)}")
            yield "处理过程中发生错误"




    def get_formatted_history(self):
        session_id = self.config['configurable']['session_id']
        history = self.get_session_history(session_id)
        formatted_history = self.format_conversation_history(history)
        return formatted_history


def read_file_into_devices(file_path):
    with open(file_path, 'r', encoding='utf-8') as file:
        content = file.read()
    
    devices = [device.strip() for device in content.split('\n\n') if device.strip()]
    return devices



def ret_one_question_answer(question, answer):
    return [
        {"role": "system", "type": "text", "content": f"{question}"},
        {"role": "user", "type": "text", "content": f"{answer}"},
    ]

def history_of_talk(questions, answers):

    llm_trunk = []
    for question, answer in zip(questions, answers):
        temp_array = ret_one_question_answer(question, answer)
        for temp in temp_array:
            llm_trunk.append(temp)

    return llm_trunk



def ret_pdf_info_describe(questions, answers):
    chat = LangChainChat(session_id="test_session")

    file_path = "/home/li/Python/src/Django/my_new_com/app01/core_business/train_data.txt"  
    texts = read_file_into_devices(file_path)
    chat.add_texts_to_vector_db(texts)

    trunk = history_of_talk(questions, answers)
    chat_history = {
        'conversation': trunk,
    }

    chat.load_conversation_history(session_id="test_session", history_data=chat_history)
    user_input = "50字内描述患者情况, 不要做建议"

    response = chat.run_chat(user_input)

    chunks = []
    string_response = ''
    for trunk in response:
        string_response += trunk

    return string_response

