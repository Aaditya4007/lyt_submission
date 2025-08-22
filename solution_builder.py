"""
Solution Builder
Creates solutions both with and without similar questions to measure impact.
"""

import google.generativeai as genai
from typing import List, Dict, Any, Optional
import json
import logging
from config import GEMINI_API_KEY, GEMINI_MODEL

class SolutionBuilder:
    def __init__(self):
        """Initialize the solution builder with Gemini API"""
        genai.configure(api_key=GEMINI_API_KEY)
        self.model = genai.GenerativeModel(GEMINI_MODEL)
        self.logger = logging.getLogger(__name__)
        self.logger.info(f"🤖 SolutionBuilder initialized with model: {GEMINI_MODEL}")
    
    def build_solution_without_context(self, question: str, subject: str) -> Dict[str, Any]:
        """Generate solution without any similar questions context"""
        
        prompt = f"""
You are an expert STEM tutor specializing in {subject}. Your goal is to provide a clear, step-by-step solution to the following problem as if you were explaining it to a student who wants to understand both the solution and the reasoning behind each step.

**Question:**
{question}

**Instructions:**
1. Think step-by-step to arrive at the solution.
2. For each step, clearly explain the reasoning behind it (e.g., "First, we apply the formula for kinetic energy because...").
3. Show all mathematical work and calculations.
4. Identify key concepts being used.
5. Mention common mistakes students might make.
6. Provide the final answer clearly.

**Example of High-Quality Step:**
{{
  "step_number": 1,
  "description": "Identify the given information and what we need to find",
  "work": "Given: mass = 5kg, velocity = 2m/s. Find: kinetic energy",
  "explanation": "We start by clearly identifying our known variables and the target quantity. This helps us choose the appropriate formula and avoid confusion."
}}

**Output Format:**
Return ONLY a single, valid JSON object with this exact structure:
{{
  "approach": "<overall solution strategy and why this approach is chosen>",
  "steps": [
    {{
      "step_number": 1,
      "description": "<what we're doing in this step>",
      "work": "<mathematical work, calculations, or reasoning>",
      "explanation": "<why we're doing this step and how it connects to the solution>"
    }}
  ],
  "final_answer": "<final numerical or symbolic answer with units>",
  "key_concepts": ["<concept1>", "<concept2>"],
  "common_mistakes": ["<mistake1>", "<mistake2>"],
  "confidence_level": <1-10>,
  "solution_quality_indicators": {{
    "completeness": <1-10>,
    "clarity": <1-10>,
    "mathematical_rigor": <1-10>
  }}
}}
        """
        
        try:
            response = self.model.generate_content(prompt)
            
            # Check if response is valid before accessing text
            if not response.candidates or not response.candidates[0].content.parts:
                self.logger.error(f"Empty response from API. Finish reason: {response.candidates[0].finish_reason if response.candidates else 'No candidates'}")
                return self._get_default_solution("without_context")
            
            response_text = response.text.strip()
            
            # Extract JSON from response if it's wrapped in markdown
            if "```json" in response_text:
                start = response_text.find("```json") + 7
                end = response_text.find("```", start)
                response_text = response_text[start:end].strip()
            elif "```" in response_text:
                start = response_text.find("```") + 3
                end = response_text.find("```", start)
                response_text = response_text[start:end].strip()
            
            # Sanitize the response by replacing single backslashes with double backslashes
            sanitized_response = response_text.replace('\\', '\\\\')
            
            solution = json.loads(sanitized_response)
            solution["solution_type"] = "without_context"
            solution["context_used"] = None
            return solution
        except json.JSONDecodeError as e:
            self.logger.error(f"JSON parsing error generating solution without context: {e}")
            self.logger.error(f"Original response text: {response_text if 'response_text' in locals() else 'No response'}")
            self.logger.error(f"Sanitized response text: {sanitized_response if 'sanitized_response' in locals() else 'No sanitized response'}")
            return self._get_default_solution("without_context")
        except Exception as e:
            self.logger.error(f"Error generating solution without context: {e}")
            # Safely log response text only if it's accessible
            try:
                if 'response' in locals() and hasattr(response, 'text'):
                    self.logger.error(f"Response text: {response.text}")
                else:
                    self.logger.error("Response text: Not accessible")
            except:
                self.logger.error("Response text: Could not access")
            return self._get_default_solution("without_context")
    
    def build_solution_with_context(self, question: str, similar_questions: List[Dict], 
                                  subject: str) -> Dict[str, Any]:
        """Generate solution using similar questions and their approaches"""
        
        # Format similar questions context
        context_text = self._format_similar_questions_context(similar_questions)
        
        prompt = f"""
You are an expert STEM tutor specializing in {subject}. Your task is to provide a detailed, step-by-step solution to the main question, explicitly using the provided similar questions as a guide for your approach and methodology.

**Main Question:**
{question}

**Context from Similar Questions:**
{context_text}

**Instructions:**
1. Carefully analyze the similar questions and their solution approaches.
2. Leverage the most relevant approaches from the similar questions to inform your solution strategy.
3. For each step, explain your reasoning clearly. If you use an approach from a similar question, explicitly reference it.
4. Show all mathematical work and calculations.
5. Demonstrate how the context improved your solution approach.
6. Provide the final answer clearly with appropriate units.

**Example of Context-Informed Step:**
{{
  "step_number": 2,
  "description": "Apply the kinetic energy formula",
  "work": "KE = (1/2) × m × v² = (1/2) × 5kg × (2m/s)² = 10J",
  "explanation": "Using the kinetic energy formula as demonstrated in Similar Problem 1, we substitute our known values. This approach is directly transferable because both problems involve calculating energy from mass and velocity.",
  "similar_question_reference": "Similar Problem 1 - energy calculation method"
}}

**Output Format:**
Return ONLY a single, valid JSON object with this exact structure:
{{
  "approach": "<overall solution strategy informed by similar questions>",
  "context_insights": "<how similar questions influenced your approach>",
  "steps": [
    {{
      "step_number": 1,
      "description": "<what we're doing in this step>",
      "work": "<mathematical work, calculations, or reasoning>",
      "explanation": "<why we're doing this step and how it connects to the solution>",
      "similar_question_reference": "<which similar question inspired this step, if any>"
    }}
  ],
  "final_answer": "<final numerical or symbolic answer with units>",
  "key_concepts": ["<concept1>", "<concept2>"],
  "common_mistakes": ["<mistake1>", "<mistake2>"],
  "confidence_level": <1-10>,
  "solution_quality_indicators": {{
    "completeness": <1-10>,
    "clarity": <1-10>,
    "mathematical_rigor": <1-10>
  }},
  "context_utilization": {{
    "questions_referenced": <number of similar questions actually used>,
    "approach_adaptation": "<how approaches were adapted from similar questions>",
    "context_helpfulness": <1-10>
  }}
}}
        """
        
        try:
            response = self.model.generate_content(prompt)
            
            # Check if response is valid before accessing text
            if not response.candidates or not response.candidates[0].content.parts:
                self.logger.error(f"Empty response from API. Finish reason: {response.candidates[0].finish_reason if response.candidates else 'No candidates'}")
                return self._get_default_solution("with_context")
            
            response_text = response.text.strip()
            
            # Extract JSON from response if it's wrapped in markdown
            if "```json" in response_text:
                start = response_text.find("```json") + 7
                end = response_text.find("```", start)
                response_text = response_text[start:end].strip()
            elif "```" in response_text:
                start = response_text.find("```") + 3
                end = response_text.find("```", start)
                response_text = response_text[start:end].strip()
            
            # Sanitize the response by replacing single backslashes with double backslashes
            sanitized_response = response_text.replace('\\', '\\\\')
            
            solution = json.loads(sanitized_response)
            solution["solution_type"] = "with_context"
            solution["context_used"] = similar_questions
            return solution
        except json.JSONDecodeError as e:
            self.logger.error(f"JSON parsing error generating solution with context: {e}")
            self.logger.error(f"Original response text: {response_text if 'response_text' in locals() else 'No response'}")
            self.logger.error(f"Sanitized response text: {sanitized_response if 'sanitized_response' in locals() else 'No sanitized response'}")
            return self._get_default_solution("with_context")
        except Exception as e:
            self.logger.error(f"Error generating solution with context: {e}")
            # Safely log response text only if it's accessible
            try:
                if 'response' in locals() and hasattr(response, 'text'):
                    self.logger.error(f"Response text: {response.text}")
                else:
                    self.logger.error("Response text: Not accessible")
            except:
                self.logger.error("Response text: Could not access")
            return self._get_default_solution("with_context")
    
    def _format_similar_questions_context(self, similar_questions: List[Dict]) -> str:
        """Format similar questions for prompt context with enhanced structure"""
        context_parts = []
        
        for i, sim_q in enumerate(similar_questions, 1):
            context_part = f"""
**SIMILAR PROBLEM {i}:**
- **Question:** {sim_q.get('similar_question_text', '')}
- **Solution Approach:** {sim_q.get('summarized_solution_approach', '')}
- **Similarity Score:** {sim_q.get('similarity_score', 0):.2f}
- **Reference ID:** Similar Problem {i}

**Key Transferable Elements:**
- Method: {self._extract_method_from_approach(sim_q.get('summarized_solution_approach', ''))}
- Concepts: {self._extract_concepts_from_approach(sim_q.get('summarized_solution_approach', ''))}
            """
            context_parts.append(context_part)
        
        return "\n".join(context_parts)
    
    def _extract_method_from_approach(self, approach: str) -> str:
        """Extract key method from solution approach"""
        if not approach:
            return "Not specified"
        
        # Look for common method indicators
        method_keywords = {
            "formula": "formula application",
            "equation": "equation solving", 
            "substitution": "substitution method",
            "integration": "integration technique",
            "differentiation": "differentiation method",
            "factoring": "factoring approach",
            "graphical": "graphical analysis",
            "conservation": "conservation principles"
        }
        
        approach_lower = approach.lower()
        for keyword, method in method_keywords.items():
            if keyword in approach_lower:
                return method
        
        return "General problem-solving approach"
    
    def _extract_concepts_from_approach(self, approach: str) -> str:
        """Extract key concepts from solution approach"""
        if not approach:
            return "Not specified"
        
        # Look for common concept indicators
        concept_keywords = {
            "energy": "energy conservation/calculation",
            "force": "force analysis", 
            "motion": "kinematics/dynamics",
            "algebra": "algebraic manipulation",
            "geometry": "geometric relationships",
            "calculus": "calculus concepts",
            "probability": "probability theory",
            "equilibrium": "equilibrium analysis"
        }
        
        approach_lower = approach.lower()
        found_concepts = []
        for keyword, concept in concept_keywords.items():
            if keyword in approach_lower:
                found_concepts.append(concept)
        
        return ", ".join(found_concepts) if found_concepts else "Core subject principles"
    
    def _get_default_solution(self, solution_type: str) -> Dict[str, Any]:
        """Return default solution when API call fails"""
        return {
            "solution_type": solution_type,
            "approach": "Could not generate solution due to API error",
            "steps": [],
            "final_answer": "Error in solution generation",
            "key_concepts": [],
            "common_mistakes": [],
            "confidence_level": 0,
            "solution_quality_indicators": {
                "completeness": 0,
                "clarity": 0,
                "mathematical_rigor": 0
            },
            "error": "API call failed"
        }
    
    def evaluate_solution_quality(self, solution: Dict[str, Any], 
                                original_question: str, subject: str) -> Dict[str, Any]:
        """Evaluate the quality of a generated solution"""
        
        prompt = f"""
        You are an expert {subject} educator. Evaluate the quality of this solution.
        
        ORIGINAL QUESTION:
        {original_question}
        
        SOLUTION TO EVALUATE:
        {json.dumps(solution, indent=2)}
        
        Evaluate the solution on these criteria (scale 1-10):
        1. Correctness: Is the solution mathematically/scientifically correct?
        2. Completeness: Are all steps included and necessary components covered?
        3. Clarity: Is the explanation clear and easy to follow?
        4. Pedagogical Value: Would this help a student learn?
        5. Efficiency: Is the solution method efficient and elegant?
        
        Provide response as JSON:
        {{
            "correctness": <1-10>,
            "completeness": <1-10>, 
            "clarity": <1-10>,
            "pedagogical_value": <1-10>,
            "efficiency": <1-10>,
            "overall_quality": <1-10>,
            "strengths": ["<strength1>", "<strength2>"],
            "weaknesses": ["<weakness1>", "<weakness2>"],
            "improvement_suggestions": ["<suggestion1>", "<suggestion2>"]
        }}
        """
        
        try:
            response = self.model.generate_content(prompt)
            
            # Check if response is valid before accessing text
            if not response.candidates or not response.candidates[0].content.parts:
                self.logger.error(f"Empty response from API during quality evaluation. Finish reason: {response.candidates[0].finish_reason if response.candidates else 'No candidates'}")
                return {
                    "correctness": 0, "completeness": 0, "clarity": 0,
                    "pedagogical_value": 0, "efficiency": 0, "overall_quality": 0,
                    "strengths": [], "weaknesses": ["API response blocked"],
                    "improvement_suggestions": ["Retry with modified prompt"]
                }
            
            quality_eval = json.loads(response.text.strip())
            return quality_eval
        except Exception as e:
            self.logger.error(f"Error evaluating solution quality: {e}")
            return {
                "correctness": 0, "completeness": 0, "clarity": 0,
                "pedagogical_value": 0, "efficiency": 0, "overall_quality": 0,
                "strengths": [], "weaknesses": ["Could not evaluate"],
                "improvement_suggestions": ["Retry evaluation"]
            }
