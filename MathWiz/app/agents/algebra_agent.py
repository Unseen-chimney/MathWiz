"""
Algebra Agent - Specialized in algebra problems.
"""
from typing import Dict, Any
import uuid
from datetime import datetime
from .base_agent import BaseAgent


class AlgebraAgent(BaseAgent):
    """Agent specialized in algebra problems"""
    
    def __init__(self, llm_service=None):
        super().__init__("Algebra Agent", llm_service)
        self.capabilities = [
            "linear equations",
            "quadratic equations",
            "polynomials",
            "factoring",
            "systems of equations"
        ]
        self.keywords = [
            "solve", "equation", "variable", "algebra", "factor",
            "polynomial", "quadratic", "linear", "x =", "y =",
            "simplify", "expand", "expression", "system", "inequality",
            "= 0", "x+", "x-", "x*", "2x", "3x", "ax", "bx",
            "if x=", "if y=", "x =", "y =", "x^2", "y^2", "substitute",
            "evaluate", "x=", "y=", "z=", "what is x", "what is y", "find x", "find y"
        ]
    
    def can_handle(self, problem: str) -> bool:
        """Check if this is an algebra problem"""
        problem_lower = problem.lower()
        return any(keyword in problem_lower for keyword in self.keywords)
    
    def solve(self, problem: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Solve an algebra problem using RAG first, LLM as fallback.
        
        Args:
            problem: The algebra problem
            context: Additional context from RAG or conversation
            
        Returns:
            Solution dictionary
        """
        # Try RAG first
        if context and context.get("rag_results"):
            rag_content = context["rag_results"]
            if len(rag_content) > 100:
                prompt = self._prepare_prompt_with_rag(problem, rag_content)
                
                if self.llm_service:
                    answer = self.llm_service.generate(prompt)
                else:
                    answer = f"Based on textbook content:\n\n{rag_content[:500]}..."
                
                return {
                    "solution_id": str(uuid.uuid4()),
                    "question": problem,
                    "answer": answer,
                    "agent": self.name,
                    "method_source": "RAG + LLM",
                    "confidence": 0.92,
                    "created_at": datetime.utcnow()
                }
        
        # Fallback to LLM only if RAG didn't provide good content
        prompt = self._prepare_prompt(problem, context)
        
        if self.llm_service:
            answer = self.llm_service.generate(prompt)
        else:
            answer = f"[Algebra Agent] Solution for: {problem}\n(LLM service not configured)"
        
        solution = {
            "solution_id": str(uuid.uuid4()),
            "question": problem,
            "answer": answer,
            "agent": self.name,
            "method_source": "LLM + Algebra Knowledge",
            "confidence": 0.88,
            "created_at": datetime.utcnow()
        }
        
        return solution
    
    def _prepare_prompt_with_rag(self, problem: str, rag_content: str) -> str:
        """Prepare prompt with RAG context"""
        return f"""You are an algebra expert. Use the textbook content below to solve the problem.

Textbook Content:
{rag_content}

Problem: {problem}

Provide a clear, step-by-step solution using the textbook information."""
    
    def _prepare_prompt(self, problem: str, context: Dict[str, Any] = None) -> str:
        """Prepare prompt for LLM"""
        prompt = f"""You are an algebra expert. Solve the following algebra problem step by step.

Problem: {problem}
"""
        
        if context and context.get("rag_results"):
            prompt += f"\nRelevant context from textbooks:\n{context['rag_results']}\n"
        
        prompt += "\nProvide a detailed solution showing all algebraic steps."
        
        return prompt
