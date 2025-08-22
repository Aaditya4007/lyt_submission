"""
Similar Question Relevance Evaluator
Evaluates how well similar questions represent the input question across multiple dimensions.
"""

import google.generativeai as genai
from typing import List, Dict, Any
import json
import numpy as np
import logging
from datetime import datetime
from config import GEMINI_API_KEY, GEMINI_MODEL

class SimilarQuestionEvaluator:
    def __init__(self):
        """Initialize the evaluator with Gemini API"""
        genai.configure(api_key=GEMINI_API_KEY)
        self.model = genai.GenerativeModel(GEMINI_MODEL)
        self.logger = logging.getLogger(__name__)
        self.logger.info(f"🤖 SimilarQuestionEvaluator initialized with model: {GEMINI_MODEL}")
        
    def evaluate_relevance(self, question: str, similar_questions: List[Dict], subject: str) -> Dict[str, Any]:
        """
        Evaluate the relevance of similar questions across four dimensions:
        1. Conceptual Similarity
        2. Structural Similarity  
        3. Difficulty Alignment
        4. Solution Approach Transferability
        """
        evaluation_results = {
            "question_id": None,
            "subject": subject,
            "overall_score": 0.0,
            "dimension_scores": {},
            "individual_evaluations": [],
            "recommendations": []
        }
        
        for i, sim_q in enumerate(similar_questions):
            individual_eval = self._evaluate_single_question(
                question, sim_q, subject, i
            )
            evaluation_results["individual_evaluations"].append(individual_eval)
        
        # Calculate overall scores
        evaluation_results["dimension_scores"] = self._calculate_dimension_scores(
            evaluation_results["individual_evaluations"]
        )
        evaluation_results["overall_score"] = self._calculate_overall_score(
            evaluation_results["dimension_scores"]
        )
        evaluation_results["recommendations"] = self._generate_recommendations(
            evaluation_results
        )
        
        return evaluation_results
    
    def _evaluate_single_question(self, main_question: str, similar_question: Dict, 
                                subject: str, index: int) -> Dict[str, Any]:
        """Evaluate a single similar question across all dimensions"""
        
        evaluation_prompt = f"""
You are an expert curriculum developer for STEM subjects, specializing in Physics, Math, and Chemistry. Your task is to act as a judge and critically evaluate the relevance of a "similar_question" to a "main_question".

**Your thought process should be:**
1. Analyze the core concepts of both questions.
2. Compare their structure and the steps required for a solution.
3. Assess if their difficulty is comparable.
4. Determine if the method for solving one can be applied to the other.

**Example Evaluation:**

**Main Question:** "Calculate the kinetic energy of a 5kg object moving at 2m/s."
**Similar Question:** "A 10kg ball is dropped from 20m. What is its potential energy?"

**Example JSON Output:**
{{
  "conceptual_similarity": {{ "score": 8, "reasoning": "Both questions test fundamental concepts of energy in classical mechanics, but one is about kinetic energy and the other is about potential energy." }},
  "structural_similarity": {{ "score": 6, "reasoning": "The problem structures are similar in that they both require applying a single formula, but the specific formulas and variables are different." }},
  "difficulty_alignment": {{ "score": 9, "reasoning": "Both are introductory-level physics problems of comparable difficulty." }},
  "solution_transferability": {{ "score": 5, "reasoning": "The direct formula (KE = 1/2 * mv^2 vs. PE = mgh) is not transferable, but the general approach of identifying variables and applying a formula is." }}
}}

---
**Now, perform the evaluation for the following:**

**Main Question:**
{main_question}

**Similar Question:**
Question: {similar_question.get('similar_question_text', '')}
Approach: {similar_question.get('summarized_solution_approach', '')}
Original Similarity Score: {similar_question.get('similarity_score', 0)}

**Output Format:**
Return ONLY a single, valid JSON object with the specified structure. Do not include any other text or explanations outside of the JSON.
{{
  "conceptual_similarity": {{ "score": <score_0_to_10>, "reasoning": "<your_reasoning>" }},
  "structural_similarity": {{ "score": <score_0_to_10>, "reasoning": "<your_reasoning>" }},
  "difficulty_alignment": {{ "score": <score_0_to_10>, "reasoning": "<your_reasoning>" }},
  "solution_transferability": {{ "score": <score_0_to_10>, "reasoning": "<your_reasoning>" }},
  "overall_assessment": "<summary of relevance>",
  "improvement_suggestions": "<how to better utilize this similar question>"
}}
        """
        
        try:
            response = self.model.generate_content(evaluation_prompt)
            
            # Check if response is valid before accessing text
            if not response.candidates or not response.candidates[0].content.parts:
                self.logger.error(f"Empty response from API for question {index}. Finish reason: {response.candidates[0].finish_reason if response.candidates else 'No candidates'}")
                return self._get_default_evaluation(index, similar_question)
            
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
            
            result = json.loads(sanitized_response)
            result["similar_question_index"] = index
            result["original_similarity_score"] = similar_question.get('similarity_score', 0)
            return result
        except json.JSONDecodeError as e:
            self.logger.error(f"JSON parsing error for question {index}: {e}")
            self.logger.error(f"Original response text: {response_text if 'response_text' in locals() else 'No response'}")
            self.logger.error(f"Sanitized response text: {sanitized_response if 'sanitized_response' in locals() else 'No sanitized response'}")
            return self._get_default_evaluation(index, similar_question)
        except Exception as e:
            self.logger.error(f"Error evaluating question {index}: {e}")
            self.logger.error(f"Response text: {response.text if 'response' in locals() else 'No response'}")
            return self._get_default_evaluation(index, similar_question)
    
    def _calculate_dimension_scores(self, individual_evaluations: List[Dict]) -> Dict[str, float]:
        """Calculate average scores for each dimension"""
        dimensions = ["conceptual_similarity", "structural_similarity", 
                     "difficulty_alignment", "solution_transferability"]
        
        dimension_scores = {}
        for dim in dimensions:
            scores = [eval_result[dim]["score"] for eval_result in individual_evaluations 
                     if dim in eval_result]
            dimension_scores[dim] = sum(scores) / len(scores) if scores else 0.0
            
        return dimension_scores
    
    def _calculate_overall_score(self, dimension_scores: Dict[str, float]) -> float:
        """Calculate weighted overall score"""
        weights = {
            "conceptual_similarity": 0.35,
            "structural_similarity": 0.25,
            "difficulty_alignment": 0.20,
            "solution_transferability": 0.20
        }
        
        overall = sum(dimension_scores[dim] * weights[dim] 
                     for dim in dimension_scores)
        return round(overall, 2)
    
    def _generate_recommendations(self, evaluation_results: Dict) -> List[str]:
        """Generate actionable recommendations based on evaluation"""
        recommendations = []
        dim_scores = evaluation_results["dimension_scores"]
        
        if dim_scores.get("conceptual_similarity", 0) < 6:
            recommendations.append("Find questions that test the same core concepts/principles")
        
        if dim_scores.get("structural_similarity", 0) < 6:
            recommendations.append("Look for questions with similar problem structure and format")
        
        if dim_scores.get("difficulty_alignment", 0) < 6:
            recommendations.append("Ensure similar questions match the difficulty level")
        
        if dim_scores.get("solution_transferability", 0) < 6:
            recommendations.append("Select questions whose solution methods can be directly applied")
        
        if evaluation_results["overall_score"] < 6:
            recommendations.append("Consider expanding the search criteria for better similar questions")
        
        return recommendations
    
    def _get_default_evaluation(self, index: int, similar_question: Dict) -> Dict[str, Any]:
        """Return default evaluation when API call fails"""
        return {
            "similar_question_index": index,
            "original_similarity_score": similar_question.get('similarity_score', 0),
            "conceptual_similarity": {"score": 0, "reasoning": "Evaluation failed"},
            "structural_similarity": {"score": 0, "reasoning": "Evaluation failed"},
            "difficulty_alignment": {"score": 0, "reasoning": "Evaluation failed"},
            "solution_transferability": {"score": 0, "reasoning": "Evaluation failed"},
            "overall_assessment": "Could not evaluate due to API error",
            "improvement_suggestions": "Retry evaluation"
        }
    
    # ============================================================================
    # OPTIONAL DYNAMIC THRESHOLDING METHODS - These don't affect existing functionality
    # ============================================================================
    
    def calculate_dynamic_threshold(self, question_text: str, subject: str) -> Dict[str, Any]:
        """
        OPTIONAL ENHANCEMENT: Calculate adaptive threshold based on question complexity and subject
        Use this method separately to get dynamic thresholds without affecting existing evaluate_relevance
        """
        try:
            # Initialize performance tracking if not exists
            if not hasattr(self, 'threshold_performance_history'):
                self.threshold_performance_history = []
            
            base_threshold = 0.75
            
            # Subject-specific adjustments based on empirical observations
            subject_adjustments = {
                "Mathematics": 0.05,      # Math benefits from higher precision
                "Physics": 0.03,          # Physics has good concept transferability
                "Chemistry": -0.02,       # Chemistry concepts vary more
                "Biology": -0.05,         # Biology is more contextual
                "Computer Science": 0.02, # CS has good structural similarity
                "Engineering": 0.03
            }
            
            # Estimate question complexity
            complexity = self._estimate_question_complexity(question_text)
            
            # Calculate all adjustments
            subject_adj = subject_adjustments.get(subject, 0.0)
            complexity_adj = self._get_complexity_adjustment(complexity)
            performance_adj = self._get_performance_adjustment(subject)
            
            # Calculate final adaptive threshold
            adaptive_threshold = base_threshold + subject_adj + complexity_adj + performance_adj
            adaptive_threshold = max(0.5, min(0.95, adaptive_threshold))  # Clamp to valid range
            
            return {
                "adaptive_threshold": adaptive_threshold,
                "base_threshold": base_threshold,
                "question_complexity": complexity,
                "adjustments": {
                    "subject_adjustment": subject_adj,
                    "complexity_adjustment": complexity_adj,
                    "performance_adjustment": performance_adj
                },
                "reasoning": self._generate_threshold_reasoning(subject, complexity, adaptive_threshold),
                "threshold_confidence": self._calculate_threshold_confidence()
            }
            
        except Exception as e:
            self.logger.error(f"Error calculating dynamic threshold: {e}")
            return {
                "adaptive_threshold": 0.75,
                "error": str(e),
                "fallback_used": True,
                "base_threshold": 0.75
            }
    
    def _estimate_question_complexity(self, question_text: str) -> float:
        """Estimate question complexity from text features (1-10 scale)"""
        complexity_indicators = {
            "advanced_terms": ["derivative", "integral", "theorem", "proof", "analysis", "optimization", "differential", "matrix"],
            "multiple_concepts": ["and", "while", "given that", "considering", "simultaneously", "both", "either"],
            "calculation_heavy": ["calculate", "compute", "solve for", "find", "determine", "evaluate", "derive"],
            "conceptual_focus": ["explain", "describe", "why", "how", "relationship", "compare", "contrast", "interpret"]
        }
        
        text_lower = question_text.lower()
        complexity_score = 5.0  # Start with medium complexity
        
        # Check for advanced mathematical/scientific terms
        advanced_count = sum(1 for term in complexity_indicators["advanced_terms"] if term in text_lower)
        complexity_score += advanced_count * 0.8
        
        # Check for multiple interconnected concepts
        multi_count = sum(1 for term in complexity_indicators["multiple_concepts"] if term in text_lower)
        complexity_score += multi_count * 0.5
        
        # Distinguish between computational and conceptual questions
        conceptual_count = sum(1 for term in complexity_indicators["conceptual_focus"] if term in text_lower)
        computational_count = sum(1 for term in complexity_indicators["calculation_heavy"] if term in text_lower)
        
        if conceptual_count > computational_count:
            complexity_score += 1.0  # Conceptual questions often more complex
        
        # Adjust based on question length and structure
        word_count = len(question_text.split())
        if word_count > 50:
            complexity_score += 1.5  # Very long questions tend to be complex
        elif word_count > 30:
            complexity_score += 1.0
        elif word_count < 15:
            complexity_score -= 0.5  # Very short questions tend to be simpler
        
        # Check for mathematical notation or formulas
        if any(char in question_text for char in ['∫', '∑', '∂', 'dx', 'dy', '√']):
            complexity_score += 1.0
        
        return min(10.0, max(1.0, complexity_score))
    
    def _get_complexity_adjustment(self, complexity: float) -> float:
        """Get threshold adjustment based on question complexity"""
        if complexity >= 8:
            return 0.1   # High complexity needs very similar questions
        elif complexity >= 6:
            return 0.05  # Medium-high complexity
        elif complexity >= 4:
            return 0.0   # Medium complexity - use base threshold
        elif complexity >= 2:
            return -0.05 # Lower complexity can use more diverse questions
        else:
            return -0.1  # Very simple questions can use broader matches
    
    def _get_performance_adjustment(self, subject: str) -> float:
        """Get threshold adjustment based on recent performance history"""
        if not hasattr(self, 'threshold_performance_history') or not self.threshold_performance_history:
            return 0.0
        
        # Get recent performance for this subject (last 20 entries)
        recent_performance = [
            entry for entry in self.threshold_performance_history[-20:]
            if entry.get("subject") == subject
        ]
        
        if len(recent_performance) < 3:  # Need at least 3 data points
            return 0.0
        
        # Calculate average improvement score
        avg_improvement = np.mean([entry.get("improvement_score", 0) for entry in recent_performance])
        
        # Adjust threshold based on performance
        if avg_improvement < -0.15:
            return -0.08  # Poor performance - lower threshold significantly
        elif avg_improvement < -0.05:
            return -0.03  # Slightly poor performance - lower threshold slightly
        elif avg_improvement > 0.15:
            return 0.05   # Good performance - can be more selective
        elif avg_improvement > 0.05:
            return 0.02   # Slightly good performance - slightly more selective
        else:
            return 0.0    # Neutral performance - no adjustment
    
    def _generate_threshold_reasoning(self, subject: str, complexity: float, final_threshold: float) -> str:
        """Generate human-readable reasoning for threshold selection"""
        reasoning_parts = []
        
        reasoning_parts.append(f"Base threshold: 0.75 for {subject}")
        
        if complexity >= 7:
            reasoning_parts.append(f"High complexity ({complexity:.1f}/10) → stricter matching needed")
        elif complexity <= 3:
            reasoning_parts.append(f"Low complexity ({complexity:.1f}/10) → broader matching acceptable")
        
        if subject in ["Mathematics", "Physics"]:
            reasoning_parts.append(f"{subject} benefits from precise conceptual matching")
        elif subject in ["Biology", "Chemistry"]:
            reasoning_parts.append(f"{subject} allows more diverse contextual matches")
        
        reasoning_parts.append(f"Final adaptive threshold: {final_threshold:.3f}")
        
        return " | ".join(reasoning_parts)
    
    def _calculate_threshold_confidence(self) -> float:
        """Calculate confidence in threshold selection based on available data"""
        if not hasattr(self, 'threshold_performance_history'):
            return 0.5  # Low confidence with no history
        
        history_length = len(self.threshold_performance_history)
        
        if history_length >= 50:
            return 0.95  # High confidence
        elif history_length >= 20:
            return 0.8   # Good confidence
        elif history_length >= 10:
            return 0.6   # Medium confidence
        elif history_length >= 5:
            return 0.4   # Low-medium confidence
        else:
            return 0.2   # Very low confidence
    
    def filter_questions_by_adaptive_threshold(self, evaluation_results: Dict, 
                                             custom_threshold: float = None) -> Dict[str, Any]:
        """
        OPTIONAL ENHANCEMENT: Filter similar questions using adaptive threshold
        Use this after calling evaluate_relevance() to get optimally filtered results
        """
        try:
            # Get threshold to use
            if custom_threshold is not None:
                threshold_to_use = custom_threshold
                threshold_source = "custom"
            else:
                # Calculate adaptive threshold
                question_text = evaluation_results.get("question_text", "")
                subject = evaluation_results.get("subject", "")
                threshold_info = self.calculate_dynamic_threshold(question_text, subject)
                threshold_to_use = threshold_info.get("adaptive_threshold", 0.75)
                threshold_source = "adaptive"
            
            # Filter individual evaluations
            individual_evaluations = evaluation_results.get("individual_evaluations", [])
            filtered_questions = []
            
            for eval_result in individual_evaluations:
                # Calculate overall relevance for this question
                overall_relevance = self._calculate_single_question_relevance(eval_result)
                eval_result["overall_relevance"] = overall_relevance
                
                if overall_relevance >= threshold_to_use:
                    filtered_questions.append(eval_result)
            
            return {
                "filtered_questions": filtered_questions,
                "threshold_used": threshold_to_use,
                "threshold_source": threshold_source,
                "original_count": len(individual_evaluations),
                "filtered_count": len(filtered_questions),
                "filter_effectiveness": len(filtered_questions) / max(len(individual_evaluations), 1),
                "quality_improvement": self._calculate_quality_improvement(individual_evaluations, filtered_questions)
            }
            
        except Exception as e:
            self.logger.error(f"Error filtering by adaptive threshold: {e}")
            return {
                "error": str(e),
                "filtered_questions": evaluation_results.get("individual_evaluations", []),
                "threshold_used": 0.75,
                "filter_effectiveness": 1.0
            }
    
    def _calculate_single_question_relevance(self, eval_result: Dict) -> float:
        """Calculate overall relevance score for a single question"""
        try:
            scores = []
            dimensions = ["conceptual_similarity", "structural_similarity", "difficulty_alignment", "solution_transferability"]
            weights = [0.35, 0.25, 0.20, 0.20]
            
            for dim, weight in zip(dimensions, weights):
                if dim in eval_result and isinstance(eval_result[dim], dict):
                    score = eval_result[dim].get("score", 0)
                    scores.append(score * weight)
            
            return sum(scores) if scores else 0.0
        except:
            return 0.0
    
    def _calculate_quality_improvement(self, original_questions: List[Dict], filtered_questions: List[Dict]) -> float:
        """Calculate quality improvement from filtering"""
        if not original_questions:
            return 0.0
        
        original_avg = np.mean([self._calculate_single_question_relevance(q) for q in original_questions])
        
        if not filtered_questions:
            return -original_avg  # Complete filtering reduces quality to 0
        
        filtered_avg = np.mean([self._calculate_single_question_relevance(q) for q in filtered_questions])
        
        return filtered_avg - original_avg
    
    def update_threshold_performance(self, question_data: Dict, threshold_used: float, 
                                   improvement_score: float, context_effectiveness: float = None) -> None:
        """
        OPTIONAL ENHANCEMENT: Update performance history for threshold optimization
        Call this after processing questions to improve future threshold calculations
        """
        if not hasattr(self, 'threshold_performance_history'):
            self.threshold_performance_history = []
        
        performance_entry = {
            "timestamp": datetime.now().isoformat(),
            "subject": question_data.get("subject"),
            "question_id": question_data.get("question_id"),
            "threshold_used": threshold_used,
            "improvement_score": improvement_score,
            "context_effectiveness": context_effectiveness or 0,
            "question_complexity": self._estimate_question_complexity(
                question_data.get("question_text", "")
            )
        }
        
        self.threshold_performance_history.append(performance_entry)
        
        # Keep only recent history (last 100 entries to avoid memory issues)
        if len(self.threshold_performance_history) > 100:
            self.threshold_performance_history = self.threshold_performance_history[-100:]
        
        self.logger.info(f"Updated threshold performance history for {question_data.get('subject', 'unknown')} question")
    
    def get_threshold_optimization_report(self) -> Dict[str, Any]:
        """
        OPTIONAL ENHANCEMENT: Get comprehensive threshold optimization analysis
        Only works if update_threshold_performance() has been used to collect performance data
        """
        if not hasattr(self, 'threshold_performance_history') or len(self.threshold_performance_history) < 5:
            return {
                "message": "Insufficient performance data for optimization analysis",
                "data_points_needed": 5,
                "current_data_points": len(getattr(self, 'threshold_performance_history', [])),
                "recommendation": "Use update_threshold_performance() after processing questions to collect data"
            }
        
        # Analyze performance by threshold ranges
        threshold_ranges = [(0.5, 0.6), (0.6, 0.7), (0.7, 0.8), (0.8, 0.9), (0.9, 1.0)]
        range_analysis = {}
        
        for min_thresh, max_thresh in threshold_ranges:
            range_data = [
                entry for entry in self.threshold_performance_history
                if min_thresh <= entry.get("threshold_used", 0.75) < max_thresh
            ]
            
            if range_data:
                avg_improvement = np.mean([entry.get("improvement_score", 0) for entry in range_data])
                avg_effectiveness = np.mean([entry.get("context_effectiveness", 0) for entry in range_data])
                
                range_analysis[f"{min_thresh}-{max_thresh}"] = {
                    "sample_count": len(range_data),
                    "avg_improvement_score": avg_improvement,
                    "avg_context_effectiveness": avg_effectiveness,
                    "combined_performance_score": avg_improvement * 0.6 + (avg_effectiveness / 10) * 0.4
                }
        
        # Find optimal threshold range
        best_range = None
        best_score = -float('inf')
        
        for range_name, data in range_analysis.items():
            if data["combined_performance_score"] > best_score and data["sample_count"] >= 3:
                best_score = data["combined_performance_score"]
                best_range = range_name
        
        # Analyze by subject
        subject_analysis = {}
        subjects = set(entry.get("subject") for entry in self.threshold_performance_history)
        
        for subject in subjects:
            if subject:
                subject_data = [entry for entry in self.threshold_performance_history if entry.get("subject") == subject]
                if len(subject_data) >= 3:
                    avg_threshold = np.mean([entry.get("threshold_used", 0.75) for entry in subject_data])
                    avg_improvement = np.mean([entry.get("improvement_score", 0) for entry in subject_data])
                    
                    subject_analysis[subject] = {
                        "sample_count": len(subject_data),
                        "avg_threshold_used": avg_threshold,
                        "avg_improvement": avg_improvement,
                        "recommended_adjustment": self._calculate_subject_recommendation(avg_improvement)
                    }
        
        return {
            "total_performance_entries": len(self.threshold_performance_history),
            "performance_by_threshold_range": range_analysis,
            "optimal_threshold_range": best_range,
            "optimal_performance_score": best_score if best_range else None,
            "subject_specific_analysis": subject_analysis,
            "overall_recommendation": self._generate_optimization_recommendation(best_range, best_score),
            "confidence_level": self._calculate_threshold_confidence()
        }
    
    def _calculate_subject_recommendation(self, avg_improvement: float) -> str:
        """Calculate recommendation for subject-specific threshold adjustment"""
        if avg_improvement < -0.1:
            return "Lower threshold by 0.05-0.1 to include more diverse questions"
        elif avg_improvement > 0.1:
            return "Raise threshold by 0.03-0.05 to be more selective"
        else:
            return "Current threshold range appears optimal"
    
    def _generate_optimization_recommendation(self, best_range: str, best_score: float) -> str:
        """Generate overall optimization recommendation"""
        if not best_range:
            return "Need more diverse threshold data to determine optimal range"
        
        if best_score > 0.1:
            return f"Strong evidence suggests optimal threshold range is {best_range} (performance score: {best_score:.3f})"
        elif best_score > 0:
            return f"Moderate evidence suggests {best_range} may be optimal (performance score: {best_score:.3f})"
        else:
            return f"Current data suggests {best_range} range, but performance is mixed (score: {best_score:.3f})"
    
    def get_adaptive_filtering_stats(self) -> Dict[str, Any]:
        """
        OPTIONAL ENHANCEMENT: Get statistics about adaptive filtering effectiveness
        Shows how well the dynamic thresholding is working
        """
        if not hasattr(self, 'threshold_performance_history') or not self.threshold_performance_history:
            return {"message": "No adaptive filtering data available"}
        
        # Calculate filtering effectiveness metrics
        total_evaluations = len(self.threshold_performance_history)
        
        # Group by complexity ranges
        complexity_ranges = [(1, 3), (3, 5), (5, 7), (7, 10)]
        complexity_analysis = {}
        
        for min_comp, max_comp in complexity_ranges:
            range_data = [
                entry for entry in self.threshold_performance_history
                if min_comp <= entry.get("question_complexity", 5) < max_comp
            ]
            
            if range_data:
                avg_threshold = np.mean([entry.get("threshold_used", 0.75) for entry in range_data])
                avg_improvement = np.mean([entry.get("improvement_score", 0) for entry in range_data])
                
                complexity_analysis[f"complexity_{min_comp}-{max_comp}"] = {
                    "count": len(range_data),
                    "avg_threshold": avg_threshold,
                    "avg_improvement": avg_improvement,
                    "threshold_variance": np.std([entry.get("threshold_used", 0.75) for entry in range_data])
                }
        
        return {
            "total_adaptive_evaluations": total_evaluations,
            "complexity_based_analysis": complexity_analysis,
            "threshold_adaptation_range": {
                "min_threshold_used": min(entry.get("threshold_used", 0.75) for entry in self.threshold_performance_history),
                "max_threshold_used": max(entry.get("threshold_used", 0.75) for entry in self.threshold_performance_history),
                "avg_threshold_used": np.mean([entry.get("threshold_used", 0.75) for entry in self.threshold_performance_history])
            },
            "adaptation_effectiveness": self._calculate_adaptation_effectiveness()
        }
    
    def _calculate_adaptation_effectiveness(self) -> float:
        """Calculate how effective the adaptive thresholding is"""
        if not hasattr(self, 'threshold_performance_history') or len(self.threshold_performance_history) < 10:
            return 0.0
        
        # Compare performance of adaptive thresholds vs fixed threshold
        adaptive_performance = np.mean([
            entry.get("improvement_score", 0) for entry in self.threshold_performance_history
            if abs(entry.get("threshold_used", 0.75) - 0.75) > 0.02  # Significantly different from base
        ])
        
        base_performance = np.mean([
            entry.get("improvement_score", 0) for entry in self.threshold_performance_history
            if abs(entry.get("threshold_used", 0.75) - 0.75) <= 0.02  # Close to base threshold
        ])
        
        if base_performance == 0:
            return 0.5  # No comparison possible
        
        return max(0, min(1, (adaptive_performance - base_performance) + 0.5))  # Normalize to [0,1]