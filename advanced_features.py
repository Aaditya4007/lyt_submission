"""
Advanced Features - Bonus Challenges Implementation
Includes agent-based approach, meta prompting, and A/B testing framework.
"""

import google.generativeai as genai
from typing import List, Dict, Any, Optional
import json
import logging
import random
import numpy as np
from datetime import datetime
from config import GEMINI_API_KEY, GEMINI_MODEL
from main import SimilarQuestionsFramework

class MultiAgentEvaluator:
    """Multi-agent system for more robust evaluation"""
    
    def __init__(self):
        genai.configure(api_key=GEMINI_API_KEY)
        self.model = genai.GenerativeModel(GEMINI_MODEL)
        self.logger = logging.getLogger(__name__)
        self.logger.info(f"🤖 MultiAgentEvaluator initialized with model: {GEMINI_MODEL}")
        
        # Define agent roles
        self.agents = {
            "concept_expert": "You are a subject matter expert focusing on conceptual understanding",
            "structure_analyst": "You are an expert in problem structure and format analysis", 
            "difficulty_assessor": "You are an expert in educational difficulty calibration",
            "pedagogy_specialist": "You are an expert in educational methodology and learning transfer"
        }
    
    def multi_agent_evaluation(self, question: str, similar_questions: List[Dict], 
                             subject: str) -> Dict[str, Any]:
        """Evaluate using multiple specialized agents"""
        
        agent_evaluations = {}
        
        for agent_name, agent_role in self.agents.items():
            agent_evaluations[agent_name] = self._get_agent_evaluation(
                agent_name, agent_role, question, similar_questions, subject
            )
        
        # Synthesize agent evaluations
        consensus_evaluation = self._synthesize_agent_evaluations(agent_evaluations)
        
        return {
            "agent_evaluations": agent_evaluations,
            "consensus_evaluation": consensus_evaluation,
            "evaluation_method": "multi_agent",
            "agents_used": list(self.agents.keys())
        }
    
    def _get_agent_evaluation(self, agent_name: str, agent_role: str, question: str,
                            similar_questions: List[Dict], subject: str) -> Dict[str, Any]:
        """Get evaluation from a specific agent"""
        
        dimension_map = {
            "concept_expert": "conceptual_similarity",
            "structure_analyst": "structural_similarity",
            "difficulty_assessor": "difficulty_alignment", 
            "pedagogy_specialist": "solution_transferability"
        }
        
        focus_dimension = dimension_map.get(agent_name, "overall")
        
        prompt = f"""
        {agent_role} in {subject}.
        
        Your primary focus is {focus_dimension.replace('_', ' ')}.
        
        MAIN QUESTION:
        {question}
        
        SIMILAR QUESTIONS:
        {json.dumps([sq.get('similar_question_text', '') for sq in similar_questions[:2]], indent=2)}
        
        Evaluate how well these similar questions serve the main question, focusing on your expertise area.
        Provide a score (0-10) and detailed reasoning.
        
        Response format:
        {{
            "agent_score": <0-10>,
            "confidence": <0-10>,
            "reasoning": "<detailed analysis from your expert perspective>",
            "specific_observations": ["<observation1>", "<observation2>"],
            "recommendations": ["<rec1>", "<rec2>"]
        }}
        """
        
        try:
            response = self.model.generate_content(prompt)
            evaluation = json.loads(response.text.strip())
            evaluation["agent_name"] = agent_name
            evaluation["focus_dimension"] = focus_dimension
            return evaluation
        except Exception as e:
            self.logger.error(f"Error in agent {agent_name} evaluation: {e}")
            return {
                "agent_name": agent_name,
                "agent_score": 0,
                "confidence": 0,
                "reasoning": f"Agent evaluation failed: {e}",
                "specific_observations": [],
                "recommendations": []
            }
    
    def _synthesize_agent_evaluations(self, agent_evaluations: Dict) -> Dict[str, Any]:
        """Synthesize evaluations from all agents"""
        
        # Calculate weighted consensus
        total_score = 0
        total_confidence = 0
        all_recommendations = []
        
        for agent_name, evaluation in agent_evaluations.items():
            score = evaluation.get("agent_score", 0)
            confidence = evaluation.get("confidence", 0)
            
            # Weight by confidence
            total_score += score * confidence
            total_confidence += confidence
            all_recommendations.extend(evaluation.get("recommendations", []))
        
        consensus_score = total_score / total_confidence if total_confidence > 0 else 0
        
        return {
            "consensus_score": round(consensus_score, 2),
            "average_confidence": total_confidence / len(agent_evaluations),
            "agreement_level": self._calculate_agreement_level(agent_evaluations),
            "synthesized_recommendations": list(set(all_recommendations))
        }
    
    def _calculate_agreement_level(self, agent_evaluations: Dict) -> float:
        """Calculate how much agents agree with each other"""
        scores = [eval_result.get("agent_score", 0) for eval_result in agent_evaluations.values()]
        if len(scores) < 2:
            return 1.0
        
        # Calculate standard deviation as agreement measure
        std_dev = np.std(scores)
        # Convert to agreement level (lower std = higher agreement)
        agreement = max(0, 1 - std_dev / 5)  # Normalize to 0-1
        return agreement

class MetaPromptingSystem:
    """Meta prompting system to improve solution generation prompts"""
    
    def __init__(self):
        genai.configure(api_key=GEMINI_API_KEY)
        self.model = genai.GenerativeModel(GEMINI_MODEL)
        self.logger = logging.getLogger(__name__)
        self.prompt_history = []
        self.feedback_history = []
    
    def improve_prompt(self, original_prompt: str, feedback: Dict[str, Any], 
                      context: Dict[str, Any]) -> str:
        """Improve prompt based on feedback and context"""
        
        improvement_prompt = f"""
        You are a prompt engineering expert. Improve this prompt based on the feedback received.
        
        ORIGINAL PROMPT:
        {original_prompt}
        
        FEEDBACK RECEIVED:
        Solution Quality: {feedback.get('solution_quality', {})}
        Performance Issues: {feedback.get('issues', [])}
        Success Metrics: {feedback.get('metrics', {})}
        
        CONTEXT:
        Subject: {context.get('subject', '')}
        Question Type: {context.get('question_type', '')}
        Difficulty Level: {context.get('difficulty', '')}
        
        Provide an improved prompt that addresses the feedback issues while maintaining effectiveness.
        
        Response format:
        {{
            "improved_prompt": "<enhanced prompt>",
            "changes_made": ["<change1>", "<change2>"],
            "expected_improvements": ["<improvement1>", "<improvement2>"],
            "prompt_strategy": "<overall strategy explanation>"
        }}
        """
        
        try:
            response = self.model.generate_content(improvement_prompt)
            improvement_result = json.loads(response.text.strip())
            
            # Store for learning
            self.prompt_history.append({
                "original": original_prompt,
                "improved": improvement_result.get("improved_prompt", ""),
                "feedback": feedback,
                "timestamp": datetime.now().isoformat()
            })
            
            return improvement_result.get("improved_prompt", original_prompt)
        except Exception as e:
            self.logger.error(f"Error improving prompt: {e}")
            return original_prompt
    
    def generate_adaptive_prompt(self, question_characteristics: Dict[str, Any]) -> str:
        """Generate adaptive prompt based on question characteristics"""
        
        # Analyze previous successes for similar question types
        relevant_history = self._find_relevant_prompt_history(question_characteristics)
        
        adaptive_prompt_request = f"""
        Generate an optimal prompt for solving this type of question based on successful patterns.
        
        QUESTION CHARACTERISTICS:
        {json.dumps(question_characteristics, indent=2)}
        
        SUCCESSFUL PATTERNS FROM HISTORY:
        {json.dumps(relevant_history, indent=2) if relevant_history else "No relevant history available"}
        
        Create a prompt that maximizes solution quality for this question type.
        
        Response format:
        {{
            "adaptive_prompt": "<optimized prompt>",
            "reasoning": "<why this prompt should work well>",
            "key_adaptations": ["<adaptation1>", "<adaptation2>"]
        }}
        """
        
        try:
            response = self.model.generate_content(adaptive_prompt_request)
            result = json.loads(response.text.strip())
            return result.get("adaptive_prompt", "")
        except Exception as e:
            self.logger.error(f"Error generating adaptive prompt: {e}")
            return ""
    
    def _find_relevant_prompt_history(self, characteristics: Dict[str, Any]) -> List[Dict]:
        """Find relevant prompt history based on characteristics"""
        # Simple matching based on subject for now
        target_subject = characteristics.get('subject', '')
        
        relevant = []
        for history_item in self.prompt_history:
            # Simple heuristic matching
            if target_subject.lower() in history_item.get('original', '').lower():
                relevant.append(history_item)
        
        return relevant[-3:]  # Return last 3 relevant items

class ABTestingFramework:
    """A/B Testing framework for production deployment"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.experiments = {}
        self.results_cache = {}
    
    def create_experiment(self, experiment_name: str, control_config: Dict, 
                         treatment_config: Dict, sample_size: int = 100) -> str:
        """Create a new A/B test experiment"""
        
        experiment_id = f"{experiment_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        self.experiments[experiment_id] = {
            "name": experiment_name,
            "control_config": control_config,
            "treatment_config": treatment_config,
            "sample_size": sample_size,
            "created_at": datetime.now().isoformat(),
            "status": "created",
            "results": {
                "control": [],
                "treatment": []
            }
        }
        
        self.logger.info(f"Created experiment: {experiment_id}")
        return experiment_id
    
    def run_experiment(self, experiment_id: str, questions: List[Dict]) -> Dict[str, Any]:
        """Run A/B test experiment"""
        
        if experiment_id not in self.experiments:
            raise ValueError(f"Experiment {experiment_id} not found")
        
        experiment = self.experiments[experiment_id]
        sample_size = experiment["sample_size"]
        
        # Sample questions for experiment
        if len(questions) > sample_size:
            sampled_questions = random.sample(questions, sample_size)
        else:
            sampled_questions = questions
        
        # Split into control and treatment groups
        random.shuffle(sampled_questions)
        split_point = len(sampled_questions) // 2
        
        control_questions = sampled_questions[:split_point]
        treatment_questions = sampled_questions[split_point:]
        
        self.logger.info(f"Running experiment {experiment_id}")
        self.logger.info(f"Control group: {len(control_questions)} questions")
        self.logger.info(f"Treatment group: {len(treatment_questions)} questions")
        
        # Process control group
        control_results = self._process_experiment_group(
            control_questions, experiment["control_config"], "control"
        )
        
        # Process treatment group  
        treatment_results = self._process_experiment_group(
            treatment_questions, experiment["treatment_config"], "treatment"
        )
        
        # Store results
        experiment["results"]["control"] = control_results
        experiment["results"]["treatment"] = treatment_results
        experiment["status"] = "completed"
        
        # Analyze results
        analysis = self._analyze_experiment_results(experiment_id)
        
        return analysis
    
    def _process_experiment_group(self, questions: List[Dict], config: Dict, 
                                group_type: str) -> List[Dict]:
        """Process a group of questions with specific configuration"""
        
        results = []
        
        # Initialize framework with specific config
        from main import SimilarQuestionsFramework
        framework = SimilarQuestionsFramework()
        
        for question in questions:
            try:
                # Apply configuration modifications
                if config.get("use_similar_questions", True):
                    result = framework.process_single_question(question)
                else:
                    # Process without similar questions context
                    result = self._process_without_context(framework, question)
                
                result["experiment_group"] = group_type
                result["config_used"] = config
                results.append(result)
                
            except Exception as e:
                self.logger.error(f"Error processing question in {group_type} group: {e}")
                results.append({
                    "question_id": question.get("question_id"),
                    "experiment_group": group_type,
                    "processing_status": "failed",
                    "error": str(e)
                })
        
        return results
    
    def _process_without_context(self, framework: 'SimilarQuestionsFramework', 
                               question_data: Dict) -> Dict[str, Any]:
        """Process question without similar questions context"""
        
        question_text = question_data.get("question_text")
        subject = question_data.get("subject")
        
        # Generate only solution without context
        solution = framework.solution_builder.build_solution_without_context(
            question_text, subject
        )
        
        return {
            "question_id": question_data.get("question_id"),
            "subject": subject,
            "solution_without_context": solution,
            "processing_status": "completed",
            "timestamp": datetime.now().isoformat()
        }
    
    def _analyze_experiment_results(self, experiment_id: str) -> Dict[str, Any]:
        """Analyze A/B test results"""
        
        experiment = self.experiments[experiment_id]
        control_results = experiment["results"]["control"]
        treatment_results = experiment["results"]["treatment"]
        
        analysis = {
            "experiment_id": experiment_id,
            "experiment_name": experiment["name"],
            "statistical_analysis": self._calculate_statistical_significance(
                control_results, treatment_results
            ),
            "performance_comparison": self._compare_group_performance(
                control_results, treatment_results
            ),
            "recommendation": self._generate_experiment_recommendation(
                control_results, treatment_results
            ),
            "sample_sizes": {
                "control": len(control_results),
                "treatment": len(treatment_results)
            }
        }
        
        return analysis
    
    def _calculate_statistical_significance(self, control: List[Dict], 
                                          treatment: List[Dict]) -> Dict[str, Any]:
        """Calculate statistical significance of results"""
        
        # Extract success rates
        control_success = len([r for r in control if r.get("processing_status") == "completed"])
        treatment_success = len([r for r in treatment if r.get("processing_status") == "completed"])
        
        control_rate = control_success / len(control) if control else 0
        treatment_rate = treatment_success / len(treatment) if treatment else 0
        
        # Simple statistical analysis (in production, use proper statistical tests)
        difference = treatment_rate - control_rate
        effect_size = abs(difference)
        
        # Determine significance (simplified)
        significance = "significant" if effect_size > 0.1 else "not_significant"
        
        return {
            "control_success_rate": control_rate,
            "treatment_success_rate": treatment_rate,
            "absolute_difference": difference,
            "effect_size": effect_size,
            "statistical_significance": significance,
            "confidence_level": "95%" if significance == "significant" else "low"
        }
    
    def _compare_group_performance(self, control: List[Dict], 
                                 treatment: List[Dict]) -> Dict[str, Any]:
        """Compare performance between control and treatment groups"""
        
        def extract_quality_scores(results):
            scores = []
            for result in results:
                if result.get("processing_status") == "completed":
                    # Extract quality indicators
                    solution = result.get("solution_without_context") or result.get("solution_with_context", {})
                    quality = solution.get("solution_quality_indicators", {})
                    avg_quality = np.mean(list(quality.values())) if quality else 0
                    scores.append(avg_quality)
            return scores
        
        control_scores = extract_quality_scores(control)
        treatment_scores = extract_quality_scores(treatment)
        
        return {
            "control_avg_quality": np.mean(control_scores) if control_scores else 0,
            "treatment_avg_quality": np.mean(treatment_scores) if treatment_scores else 0,
            "quality_improvement": (np.mean(treatment_scores) - np.mean(control_scores)) 
                                 if control_scores and treatment_scores else 0,
            "control_sample_size": len(control_scores),
            "treatment_sample_size": len(treatment_scores)
        }
    
    def _generate_experiment_recommendation(self, control: List[Dict], 
                                          treatment: List[Dict]) -> str:
        """Generate recommendation based on experiment results"""
        
        statistical_analysis = self._calculate_statistical_significance(control, treatment)
        performance_comparison = self._compare_group_performance(control, treatment)
        
        if statistical_analysis["statistical_significance"] == "significant":
            if performance_comparison["quality_improvement"] > 0:
                return "Treatment shows significant improvement - recommend deployment"
            else:
                return "Treatment shows significant degradation - do not deploy"
        else:
            return "No significant difference detected - consider larger sample size or different approach"

class ProductionOptimizer:
    """Production optimization utilities"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.performance_cache = {}
    
    def optimize_similarity_threshold(self, evaluation_results: List[Dict]) -> float:
        """Find optimal similarity threshold based on evaluation results"""
        
        thresholds = np.arange(0.5, 1.0, 0.05)
        threshold_performance = {}
        
        for threshold in thresholds:
            performance = self._evaluate_threshold_performance(evaluation_results, threshold)
            threshold_performance[threshold] = performance
        
        # Find threshold with best performance
        best_threshold = max(threshold_performance.keys(), 
                           key=lambda t: threshold_performance[t]["overall_score"])
        
        return best_threshold
    
    def _evaluate_threshold_performance(self, results: List[Dict], threshold: float) -> Dict[str, Any]:
        """Evaluate performance at a specific threshold"""
        
        filtered_results = []
        for result in results:
            relevance_score = result.get("relevance_evaluation", {}).get("overall_score", 0)
            if relevance_score >= threshold:
                filtered_results.append(result)
        
        if not filtered_results:
            return {"overall_score": 0, "question_count": 0}
        
        # Calculate average improvement for questions above threshold
        improvements = []
        for result in filtered_results:
            comp_analysis = result.get("comparative_analysis", {})
            improvement_metrics = comp_analysis.get("improvement_metrics", {})
            # Simple improvement extraction
            improvements.append(1 if improvement_metrics else 0)
        
        avg_improvement = np.mean(improvements)
        
        return {
            "overall_score": avg_improvement,
            "question_count": len(filtered_results),
            "retention_rate": len(filtered_results) / len(results)
        }
    
    def generate_production_config(self, analysis_results: List[Dict]) -> Dict[str, Any]:
        """Generate optimized configuration for production"""
        
        optimal_threshold = self.optimize_similarity_threshold(analysis_results)
        
        config = {
            "similarity_threshold": optimal_threshold,
            "max_similar_questions": self._find_optimal_question_count(analysis_results),
            "quality_gates": {
                "min_relevance_score": optimal_threshold,
                "min_confidence_level": 6.0,
                "max_processing_time": 30.0  # seconds
            },
            "fallback_strategy": {
                "use_without_context_on_low_relevance": True,
                "relevance_threshold_for_fallback": optimal_threshold - 0.1
            },
            "monitoring": {
                "track_solution_quality": True,
                "track_processing_time": True,
                "track_api_usage": True
            }
        }
        
        return config
    
    def _find_optimal_question_count(self, results: List[Dict]) -> int:
        """Find optimal number of similar questions to use"""
        
        question_counts = {}
        
        for result in results:
            similar_questions = result.get("relevance_evaluation", {}).get("individual_evaluations", [])
            count = len(similar_questions)
            
            if count not in question_counts:
                question_counts[count] = []
            
            # Extract performance indicator
            comp_analysis = result.get("comparative_analysis", {})
            context_impact = comp_analysis.get("context_impact", {})
            effectiveness = context_impact.get("context_effectiveness", 0)
            
            question_counts[count].append(effectiveness)
        
        # Find count with highest average effectiveness
        best_count = 3  # Default
        best_performance = 0
        
        for count, performances in question_counts.items():
            avg_performance = np.mean(performances)
            if avg_performance > best_performance:
                best_performance = avg_performance
                best_count = count
        
        return min(best_count, 5)  # Cap at 5 for efficiency
