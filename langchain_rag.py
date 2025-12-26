import os
from typing import List, Dict
from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from langchain_core.messages import HumanMessage, AIMessage

load_dotenv()


class LangChainRAG:
    """LangChain-powered RAG with conversation memory"""
    
    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY not found in environment variables")
        
        # Initialize Groq LLM
        self.llm = ChatGroq(
            groq_api_key=api_key,
            model_name="llama-3.3-70b-versatile",
            temperature=0.3,
            max_tokens=500
        )
        
        # Conversation memory - stores chat history
        self.chat_history = []
        
        # Custom prompt template
        self.prompt_template = """You are a helpful AI assistant. Use the following context to answer the question.
If you don't know the answer based on the context, say so. Don't make up information.

Context:
{context}

Chat History:
{chat_history}

Question: {question}

Provide a clear, concise answer based on the context above:"""
        
        self.prompt = PromptTemplate(
            template=self.prompt_template,
            input_variables=["context", "chat_history", "question"]
        )
    
    def get_answer_with_memory(self, question: str, context_chunks: List[Dict]) -> tuple:
        """
        Generate answer using LangChain with conversation memory
        Returns: (answer, chat_history)
        """
        try:
            # Build context from chunks
            context = "\n\n".join([chunk["text"] for chunk in context_chunks])
            
            # Get chat history formatted
            chat_history_str = self._format_chat_history()
            
            # Create prompt
            formatted_prompt = self.prompt.format(
                context=context,
                chat_history=chat_history_str,
                question=question
            )
            
            # Get answer from LLM
            response = self.llm.invoke(formatted_prompt)
            answer = response.content
            
            # Save to chat history
            self.chat_history.append({
                "question": question,
                "answer": answer
            })
            
            return answer, self.chat_history
        
        except Exception as e:
            return f"Error generating answer: {str(e)}", []
    
    def _format_chat_history(self) -> str:
        """Format chat history for prompt"""
        if not self.chat_history:
            return "No previous conversation."
        
        # Get last 3 exchanges
        recent_history = self.chat_history[-3:]
        
        formatted = []
        for exchange in recent_history:
            formatted.append(f"Human: {exchange['question']}\nAI: {exchange['answer']}")
        
        return "\n\n".join(formatted)
    
    def get_chat_history(self) -> List[Dict]:
        """Get formatted chat history"""
        return self.chat_history
    
    def clear_memory(self):
        """Clear conversation memory"""
        self.chat_history = []