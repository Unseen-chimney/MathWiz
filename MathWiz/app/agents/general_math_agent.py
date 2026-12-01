"""
General Math Agent - Handles general math problems.
"""
from typing import Dict, Any
import uuid
from datetime import datetime
from .base_agent import BaseAgent


class GeneralMathAgent(BaseAgent):
    """Agent for general math problems"""
    
    def __init__(self, llm_service=None):
        super().__init__("General Math Agent", llm_service)
        self.capabilities = [
            "arithmetic",
            "geometry",
            "trigonometry",
            "word problems",
            "general mathematics"
        ]
        self.keywords = [
            "calculate", "compute", "find", "what is", "math",
            "geometry", "triangle", "circle", "angle", "area", "volume"
        ]
    
    def can_handle(self, problem: str) -> bool:
        """General math agent can handle any problem as fallback"""
        return True  # Fallback agent
    
    def solve(self, problem: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Solve a general math problem using RAG first, LLM as fallback.
        
        Args:
            problem: The math problem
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
                    "confidence": 0.85,
                    "created_at": datetime.utcnow()
                }
        
        # Fallback to LLM only
        prompt = self._prepare_prompt(problem, context)
        
        if self.llm_service:
            answer = self.llm_service.generate(prompt)
            method_source = "LLM + General Math Knowledge"
        else:
            answer = f"[General Math Agent] Solution for: {problem}\n(LLM service not configured)"
            method_source = "Fallback - No LLM configured"
        
        solution = {
            "solution_id": str(uuid.uuid4()),
            "question": problem,
            "answer": answer,
            "agent": self.name,
            "method_source": method_source,
            "confidence": 0.80,
            "created_at": datetime.utcnow()
        }
        
        return solution
    
    def _prepare_prompt_with_rag(self, problem: str, rag_content: str) -> str:
        """Prepare prompt with RAG context"""
        return f"""You are a mathematics expert. Use the textbook content below to solve the problem.

Textbook Content:
{rag_content}

Problem: {problem}

Provide a clear, step-by-step solution using the textbook information."""
    
    def _prepare_prompt(self, problem: str, context: Dict[str, Any] = None) -> str:
        """Try to solve simple arithmetic directly without RAG or LLM"""
        import re
        
        problem_clean = problem.lower().strip()
        
        # Check for variable substitution patterns like "if x=3 and y=7, what is x+y"
        substitution_pattern = r'(?:if |given )?([a-z])\s*=\s*(\d+(?:\.\d+)?)(?:\s+and\s+([a-z])\s*=\s*(\d+(?:\.\d+)?))?.*?what is\s+([a-z])\s*([+\-*/])\s*([a-z])'
        sub_match = re.search(substitution_pattern, problem_clean)
        
        if sub_match:
            # Extract variable assignments
            var1 = sub_match.group(1)
            val1 = float(sub_match.group(2))
            var2 = sub_match.group(3) if sub_match.group(3) else None
            val2 = float(sub_match.group(4)) if sub_match.group(4) else None
            
            # Extract expression variables and operator
            expr_var1 = sub_match.group(5)
            operator = sub_match.group(6)
            expr_var2 = sub_match.group(7)
            
            # Build variable mapping
            vars_map = {var1: val1}
            if var2:
                vars_map[var2] = val2
            
            # Check if we have all needed variables
            if expr_var1 in vars_map and expr_var2 in vars_map:
                num1 = vars_map[expr_var1]
                num2 = vars_map[expr_var2]
                
                try:
                    if operator == '+':
                        result = num1 + num2
                    elif operator == '-':
                        result = num1 - num2
                    elif operator == '*':
                        result = num1 * num2
                    elif operator == '/':
                        if num2 == 0:
                            return "Error: Division by zero is undefined."
                        result = num1 / num2
                    else:
                        return None
                    
                    if result == int(result):
                        result = int(result)
                    
                    return f"""**Direct Computation (Variable Substitution)**

Given: {var1} = {int(num1) if num1 == int(num1) else num1}{f', {var2} = {int(num2) if num2 == int(num2) else num2}' if var2 else ''}

{expr_var1} {operator} {expr_var2} = {int(num1) if num1 == int(num1) else num1} {operator} {int(num2) if num2 == int(num2) else num2} = **{result}**

This is a simple substitution and arithmetic calculation."""
                except:
                    pass
        
        # Pattern for direct "what is X + Y" or "X + Y" or "calculate X + Y"
        patterns = [
            r'(?:what is |calculate |compute )?(\d+(?:\.\d+)?)\s*([+\-*/])\s*(\d+(?:\.\d+)?)',
            r'^(\d+(?:\.\d+)?)\s*([+\-*/])\s*(\d+(?:\.\d+)?)$'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, problem_clean)
            if match:
                num1 = float(match.group(1))
                operator = match.group(2)
                num2 = float(match.group(3))
                
                try:
                    if operator == '+':
                        result = num1 + num2
                    elif operator == '-':
                        result = num1 - num2
                    elif operator == '*':
                        result = num1 * num2
                    elif operator == '/':
                        if num2 == 0:
                            return "Error: Division by zero is undefined."
                        result = num1 / num2
                    else:
                        return None
                    
                    # Format result nicely
                    if result == int(result):
                        result = int(result)
                    
                    return f"""**Direct Computation**

{int(num1) if num1 == int(num1) else num1} {operator} {int(num2) if num2 == int(num2) else num2} = **{result}**

This is a simple arithmetic calculation that can be computed directly."""
                except:
                    return None
        
        """Prepare prompt for LLM without RAG"""
        prompt = f"""You are a mathematics expert. Solve the following problem step by step.

Problem: {problem}
"""
        
        if context and context.get("rag_results"):
            prompt += f"\nRelevant context from textbooks:\n{context['rag_results']}\n"
        
        prompt += "\nProvide a clear, step-by-step solution."
        
        return prompt
