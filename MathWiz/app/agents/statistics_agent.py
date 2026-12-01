"""
Statistics Agent - Specialized in statistics and probability problems.
"""
from typing import Dict, Any
import uuid
from datetime import datetime
from .base_agent import BaseAgent


class StatisticsAgent(BaseAgent):
    """Agent specialized in statistics and probability"""
    
    def __init__(self, llm_service=None):
        super().__init__("Statistics Agent", llm_service)
        self.capabilities = [
            "probability",
            "statistics",
            "data analysis",
            "distributions",
            "hypothesis testing"
        ]
        self.keywords = [
            "probability", "statistics", "mean", "median", "mode",
            "variance", "standard deviation", "distribution", "sample",
            "hypothesis", "confidence interval", "correlation",
            "average", "data", "random", "chance", "likely", "odds",
            "normal", "binomial", "poisson", "regression", "histogram",
            "what is the mean", "what is the average", "find the median",
            "standard dev", "std dev", "prob", "likelihood"
        ]
    
    def can_handle(self, problem: str) -> bool:
        """Check if this is a statistics problem"""
        problem_lower = problem.lower()
        return any(keyword in problem_lower for keyword in self.keywords)
    
    def solve(self, problem: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Solve a statistics problem using RAG first, LLM as fallback.
        
        Args:
            problem: The statistics problem
            context: Additional context from RAG or conversation
            
        Returns:
            Solution dictionary
        """
        # Try RAG first
        if context and context.get("rag_results"):
            rag_content = context["rag_results"]
            if len(rag_content) > 100:
                # Use LLM with RAG context
                prompt = f"""You are a statistics expert. Use the textbook content below to solve the problem.

Textbook Content:
{rag_content}

Problem: {problem}

Provide a clear, step-by-step solution using the textbook information."""
                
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
                    "confidence": 0.91,
                    "created_at": datetime.utcnow()
                }
        
        # Fallback to LLM only
        prompt = self._prepare_prompt(problem, context)
        
        if self.llm_service:
            answer = self.llm_service.generate(prompt)
        else:
            answer = f"[Statistics Agent] Solution for: {problem}\n(LLM service not configured)"
        
        solution = {
            "solution_id": str(uuid.uuid4()),
            "question": problem,
            "answer": answer,
            "agent": self.name,
            "method_source": "LLM + Statistics Knowledge",
            "confidence": 0.86,
            "created_at": datetime.utcnow()
        }
        
        return solution
    
    def _prepare_prompt(self, problem: str, context: Dict[str, Any] = None) -> str:
        """Prepare prompt for LLM"""
        prompt = f"""You are a statistics and probability expert. Solve the following problem step by step.

Problem: {problem}
"""
        
        if context and context.get("rag_results"):
            prompt += f"\nRelevant context from textbooks:\n{context['rag_results']}\n"
        
        prompt += "\nProvide a detailed solution with statistical reasoning and calculations."
        
        return prompt
