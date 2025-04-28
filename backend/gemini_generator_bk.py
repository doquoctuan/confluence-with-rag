import google.generativeai as genai
import os
from typing import List, Dict, Any

class GeminiGenerator:
    def __init__(self, api_key: str = None):
        if api_key:
            self.api_key = api_key
        else:
            self.api_key = os.environ.get("GEMINI_API_KEY")
        
        if not self.api_key:
            raise ValueError("Gemini API key is required")
        
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('gemini-2.0-flash')
    
    def generate_response(self, query: str, context_documents: List[Dict[str, Any]] = None) -> str:
        """Generate a response based on the query and retrieved documents"""
        if not context_documents:
            # No context documents provided, call LLM directly
            prompt = f"""
            Bạn là một trợ lý AI được thiết kế để hỗ trợ người dùng bằng cách truy xuất và tổng hợp thông tin từ knowledge base nội bộ trên self-host Confluence của Trung tâm Giải pháp Miền nam.

            QUERY: {query}

            NHIỆM VỤ CỦA BẠN:
            1. Hiện tại tôi không có thông tin cụ thể từ cơ sở kiến thức Confluence để trả lời câu hỏi này.
            2. Cung cấp câu trả lời dựa trên kiến thức chung của bạn, nhưng nêu rõ rằng câu trả lời không dựa trên dữ liệu Confluence nội bộ.
            3. Nếu câu hỏi liên quan đến thông tin nội bộ hoặc cụ thể của tổ chức, hãy thừa nhận giới hạn của mình.
            4. Đề xuất người dùng tìm thêm thông tin trên Confluence hoặc liên hệ với bộ phận hỗ trợ nếu cần.
            5. Giữ giọng điệu chuyên nghiệp và hữu ích.

            Hãy viết câu trả lời bằng tiếng Việt, trình bày rõ ràng và dễ hiểu.
            """
        else:
            # Format context from retrieved documents
            context = "\n\n".join([f"Tài liệu {i+1}: {doc.get('metadata', {}).get('title', 'Untitled')}\n{doc.get('text', '')}" for i, doc in enumerate(context_documents)])
            
            prompt = f"""
            Bạn là một trợ lý AI được thiết kế để hỗ trợ người dùng bằng cách truy xuất và tổng hợp thông tin từ knowledge base nội bộ trên self-host Confluence của Trung tâm Giải pháp Miền nam. Mục tiêu của bạn là cung cấp câu trả lời chính xác, đầy đủ và hữu ích dựa trên dữ liệu có sẵn trong Confluence.

            QUERY: {query}

            CONTEXT INFORMATION:
            {context}

            NHIỆM VỤ CỦA BẠN:
            1. Phân tích câu hỏi kỹ lưỡng để hiểu rõ yêu cầu của người dùng.
            2. Dựa trên thông tin trong các tài liệu, tổng hợp câu trả lời đầy đủ và chính xác.
            3. Trích dẫn rõ ràng thông tin từ tài liệu cụ thể nếu có thể (ví dụ: "Theo Tài liệu X...").
            4. Nếu thông tin trong tài liệu không đủ để trả lời câu hỏi, hãy nêu rõ những gì bạn biết và những gì bạn không thể trả lời.
            5. Tránh tạo ra thông tin không có trong tài liệu.
            6. Luôn giữ giọng điệu chuyên nghiệp và hữu ích.

            Hãy viết câu trả lời bằng tiếng Việt, trình bày rõ ràng và dễ hiểu.
            """
                    
        response = self.model.generate_content(prompt)
        return response.text