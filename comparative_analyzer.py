"""
Comparative Analysis System
Compares solutions generated with vs. without similar questions and quantifies improvements.
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Any
import json
import logging
from datetime import datetime

class ComparativeAnalyzer:
    def __init__(self):
        """Initialize the comparative analyzer"""
        self.logger = logging.getLogger(__name__)
        self.analysis_results = []
    
    def compare_solutions(self, question_data: Dict, solution_without: Dict, 
                         solution_with: Dict, relevance_evaluation: Dict) -> Dict[str, Any]:
        """
        Compare solutions generated with and without similar questions context
        """
        comparison_result = {
            "question_id": question_data.get("question_id"),
            "subject": question_data.get("subject"),
            "timestamp": datetime.now().isoformat(),
            "solution_comparison": {},
            "improvement_metrics": {},
            "context_impact": {},
            "recommendations": []
        }
        
        # Compare solution quality indicators
        comparison_result["solution_comparison"] = self._compare_solution_quality(
            solution_without, solution_with
        )
        
        # Calculate improvement metrics
        comparison_result["improvement_metrics"] = self._calculate_improvement_metrics(
            solution_without, solution_with, relevance_evaluation
        )
        
        # Analyze context impact
        comparison_result["context_impact"] = self._analyze_context_impact(
            solution_with, relevance_evaluation
        )
        
        # Generate recommendations
        comparison_result["recommendations"] = self._generate_comparison_recommendations(
            comparison_result
        )
        
        self.analysis_results.append(comparison_result)
        return comparison_result
    
    def _compare_solution_quality(self, solution_without: Dict, solution_with: Dict) -> Dict[str, Any]:
        """Compare quality indicators between both solutions"""
        
        without_quality = solution_without.get("solution_quality_indicators", {})
        with_quality = solution_with.get("solution_quality_indicators", {})
        
        quality_comparison = {}
        
        for metric in ["completeness", "clarity", "mathematical_rigor"]:
            without_score = without_quality.get(metric, 0)
            with_score = with_quality.get(metric, 0)
            
            quality_comparison[metric] = {
                "without_context": without_score,
                "with_context": with_score,
                "improvement": with_score - without_score,
                "improvement_percentage": ((with_score - without_score) / without_score * 100) 
                                        if without_score > 0 else 0
            }
        
        # Overall confidence comparison
        without_confidence = solution_without.get("confidence_level", 0)
        with_confidence = solution_with.get("confidence_level", 0)
        
        quality_comparison["confidence_level"] = {
            "without_context": without_confidence,
            "with_context": with_confidence,
            "improvement": with_confidence - without_confidence,
            "improvement_percentage": ((with_confidence - without_confidence) / without_confidence * 100)
                                    if without_confidence > 0 else 0
        }
        
        return quality_comparison
    
    def _calculate_improvement_metrics(self, solution_without: Dict, solution_with: Dict,
                                     relevance_evaluation: Dict) -> Dict[str, Any]:
        """Calculate quantifiable improvement metrics"""
        
        metrics = {
            "solution_length_change": {
                "without_steps": len(solution_without.get("steps", [])),
                "with_steps": len(solution_with.get("steps", [])),
                "step_count_change": len(solution_with.get("steps", [])) - len(solution_without.get("steps", []))
            },
            "concept_coverage": {
                "without_concepts": len(solution_without.get("key_concepts", [])),
                "with_concepts": len(solution_with.get("key_concepts", [])),
                "additional_concepts": len(solution_with.get("key_concepts", [])) - len(solution_without.get("key_concepts", []))
            },
            "approach_sophistication": {
                "context_utilization_score": solution_with.get("context_utilization", {}).get("context_helpfulness", 0),
                "questions_referenced": solution_with.get("context_utilization", {}).get("questions_referenced", 0),
                "approach_adaptation_quality": self._rate_approach_adaptation(solution_with)
            },
            "relevance_correlation": {
                "avg_similar_question_relevance": relevance_evaluation.get("overall_score", 0),
                "solution_improvement_correlation": self._calculate_correlation(
                    relevance_evaluation.get("overall_score", 0),
                    self._get_overall_improvement_score(solution_without, solution_with)
                )
            }
        }
        
        return metrics
    
    def _analyze_context_impact(self, solution_with: Dict, relevance_evaluation: Dict) -> Dict[str, Any]:
        """Analyze how context impacted the solution"""
        
        context_utilization = solution_with.get("context_utilization", {})
        
        impact_analysis = {
            "positive_impacts": [],
            "negative_impacts": [],
            "context_effectiveness": self._assess_context_effectiveness(
                context_utilization, relevance_evaluation
            ),
            "similar_question_usage": {
                "total_available": len(relevance_evaluation.get("individual_evaluations", [])),
                "actually_used": context_utilization.get("questions_referenced", 0),
                "usage_efficiency": self._calculate_usage_efficiency(context_utilization, relevance_evaluation)
            }
        }
        
        # Identify positive impacts
        if context_utilization.get("context_helpfulness", 0) >= 7:
            impact_analysis["positive_impacts"].append("High context helpfulness")
        
        if relevance_evaluation.get("overall_score", 0) >= 7:
            impact_analysis["positive_impacts"].append("High relevance of similar questions")
        
        # Identify negative impacts
        if context_utilization.get("context_helpfulness", 0) <= 4:
            impact_analysis["negative_impacts"].append("Low context helpfulness")
        
        if relevance_evaluation.get("overall_score", 0) <= 4:
            impact_analysis["negative_impacts"].append("Poor relevance of similar questions")
        
        return impact_analysis
    
    def _generate_comparison_recommendations(self, comparison_result: Dict) -> List[str]:
        """Generate actionable recommendations based on comparison"""
        recommendations = []
        
        improvement_metrics = comparison_result.get("improvement_metrics", {})
        context_impact = comparison_result.get("context_impact", {})
        
        # Based on solution quality improvements
        solution_comparison = comparison_result.get("solution_comparison", {})
        avg_improvement = np.mean([
            metrics.get("improvement", 0) 
            for metrics in solution_comparison.values() 
            if isinstance(metrics, dict) and "improvement" in metrics
        ])
        
        if avg_improvement > 1:
            recommendations.append("Similar questions significantly improved solution quality - continue using this approach")
        elif avg_improvement < -1:
            recommendations.append("Similar questions degraded solution quality - review selection criteria")
        else:
            recommendations.append("Similar questions had minimal impact - consider refining selection strategy")
        
        # Based on context effectiveness
        context_effectiveness = context_impact.get("context_effectiveness", 0)
        if context_effectiveness < 5:
            recommendations.append("Improve similar question selection for better context effectiveness")
        
        # Based on usage efficiency
        usage_efficiency = context_impact.get("similar_question_usage", {}).get("usage_efficiency", 0)
        if usage_efficiency < 0.5:
            recommendations.append("Many similar questions went unused - consider quality over quantity")
        
        return recommendations
    
    def generate_aggregate_report(self) -> Dict[str, Any]:
        """Generate comprehensive report across all analyzed questions"""
        if not self.analysis_results:
            return {"error": "No analysis results available"}
        
        df = pd.DataFrame(self.analysis_results)
        
        report = {
            "summary_statistics": self._calculate_summary_statistics(df),
            "performance_patterns": self._identify_performance_patterns(df),
            "subject_wise_analysis": self._analyze_by_subject(df),
            "recommendations": self._generate_aggregate_recommendations(df),
            "total_questions_analyzed": len(self.analysis_results)
        }
        
        return report
    
    def _rate_approach_adaptation(self, solution_with: Dict) -> float:
        """Rate how well the approach was adapted from similar questions"""
        context_util = solution_with.get("context_utilization", {})
        adaptation_text = context_util.get("approach_adaptation", "")
        
        # Simple heuristic based on text length and content
        if len(adaptation_text) > 100 and "adapted" in adaptation_text.lower():
            return 8.0
        elif len(adaptation_text) > 50:
            return 6.0
        else:
            return 3.0
    
    def _calculate_correlation(self, relevance_score: float, improvement_score: float) -> float:
        """Calculate correlation between relevance and improvement"""
        # Simple correlation approximation
        return min(1.0, abs(relevance_score - 5) * abs(improvement_score) / 25)
    
    def _get_overall_improvement_score(self, solution_without: Dict, solution_with: Dict) -> float:
        """Calculate overall improvement score"""
        without_quality = solution_without.get("solution_quality_indicators", {})
        with_quality = solution_with.get("solution_quality_indicators", {})
        
        improvements = []
        for metric in ["completeness", "clarity", "mathematical_rigor"]:
            without_score = without_quality.get(metric, 0)
            with_score = with_quality.get(metric, 0)
            if without_score > 0:
                improvements.append((with_score - without_score) / without_score)
        
        return np.mean(improvements) if improvements else 0
    
    def _assess_context_effectiveness(self, context_utilization: Dict, 
                                   relevance_evaluation: Dict) -> float:
        """Assess how effectively context was used"""
        helpfulness = context_utilization.get("context_helpfulness", 0)
        relevance = relevance_evaluation.get("overall_score", 0)
        usage = context_utilization.get("questions_referenced", 0)
        available = len(relevance_evaluation.get("individual_evaluations", []))
        
        usage_ratio = usage / available if available > 0 else 0
        
        # Weighted effectiveness score
        effectiveness = (helpfulness * 0.4 + relevance * 0.4 + usage_ratio * 10 * 0.2)
        return min(10.0, effectiveness)
    
    def _calculate_usage_efficiency(self, context_utilization: Dict, 
                                  relevance_evaluation: Dict) -> float:
        """Calculate how efficiently similar questions were used"""
        used = context_utilization.get("questions_referenced", 0)
        available = len(relevance_evaluation.get("individual_evaluations", []))
        
        return used / available if available > 0 else 0
    
    def _calculate_summary_statistics(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Calculate summary statistics across all analyses"""
        return {
            "avg_improvement_score": df["improvement_metrics"].apply(
                lambda x: self._extract_avg_improvement(x)
            ).mean(),
            "context_effectiveness_avg": df["context_impact"].apply(
                lambda x: x.get("context_effectiveness", 0)
            ).mean(),
            "questions_with_positive_impact": len(df[
                df["improvement_metrics"].apply(lambda x: self._extract_avg_improvement(x)) > 0
            ]),
            "questions_with_negative_impact": len(df[
                df["improvement_metrics"].apply(lambda x: self._extract_avg_improvement(x)) < 0
            ])
        }
    
    def _identify_performance_patterns(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Identify patterns in performance across questions"""
        return {
            "high_performing_characteristics": self._find_high_performing_patterns(df),
            "low_performing_characteristics": self._find_low_performing_patterns(df),
            "optimal_similarity_threshold": self._find_optimal_threshold(df)
        }
    
    def _analyze_by_subject(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze performance by subject"""
        subject_analysis = {}
        
        for subject in df["subject"].unique():
            subject_df = df[df["subject"] == subject]
            subject_analysis[subject] = {
                "question_count": len(subject_df),
                "avg_improvement": subject_df["improvement_metrics"].apply(
                    lambda x: self._extract_avg_improvement(x)
                ).mean(),
                "avg_context_effectiveness": subject_df["context_impact"].apply(
                    lambda x: x.get("context_effectiveness", 0)
                ).mean()
            }
        
        return subject_analysis
    
    def _generate_aggregate_recommendations(self, df: pd.DataFrame) -> List[str]:
        """Generate recommendations based on aggregate analysis"""
        recommendations = []
        
        avg_improvement = df["improvement_metrics"].apply(
            lambda x: self._extract_avg_improvement(x)
        ).mean()
        
        if avg_improvement > 0.1:
            recommendations.append("Similar questions are generally helpful - continue current approach")
        elif avg_improvement < -0.1:
            recommendations.append("Similar questions are hurting performance - revise selection criteria")
        else:
            recommendations.append("Similar questions have mixed impact - implement more selective filtering")
        
        return recommendations
    
    def _extract_avg_improvement(self, improvement_metrics: Dict) -> float:
        """Extract average improvement score from metrics"""
        try:
            solution_comparison = improvement_metrics.get("solution_length_change", {})
            concept_coverage = improvement_metrics.get("concept_coverage", {})
            
            # Simple average of normalized improvements
            improvements = []
            
            if "step_count_change" in solution_comparison:
                improvements.append(solution_comparison["step_count_change"] / 10)  # Normalize
            
            if "additional_concepts" in concept_coverage:
                improvements.append(concept_coverage["additional_concepts"] / 5)  # Normalize
            
            return np.mean(improvements) if improvements else 0
        except:
            return 0
    
    def _find_high_performing_patterns(self, df: pd.DataFrame) -> List[str]:
        """Find patterns in high-performing cases"""
        # Placeholder implementation
        return ["High relevance scores correlate with better improvements"]
    
    def _find_low_performing_patterns(self, df: pd.DataFrame) -> List[str]:
        """Find patterns in low-performing cases"""
        # Placeholder implementation  
        return ["Low relevance scores lead to minimal or negative improvements"]
    
    def _find_optimal_threshold(self, df: pd.DataFrame) -> float:
        """Find optimal similarity threshold"""
        # Placeholder implementation
        return 0.75
    
    def export_results(self, filepath: str) -> None:
        """Export analysis results to JSON file"""
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump({
                    "analysis_results": self.analysis_results,
                    "aggregate_report": self.generate_aggregate_report()
                }, f, indent=2, ensure_ascii=False)
            self.logger.info(f"Results exported to {filepath}")
        except Exception as e:
            self.logger.error(f"Error exporting results: {e}")
    
    def get_quantifiable_metrics(self) -> Dict[str, Any]:
        """Get key quantifiable metrics for reporting"""
        if not self.analysis_results:
            return {"error": "No analysis results available"}
        
        df = pd.DataFrame(self.analysis_results)
        
        return {
            "total_questions_analyzed": len(self.analysis_results),
            "average_improvement_score": df["improvement_metrics"].apply(
                lambda x: self._extract_avg_improvement(x)
            ).mean(),
            "questions_with_positive_impact_percentage": (
                len(df[df["improvement_metrics"].apply(lambda x: self._extract_avg_improvement(x)) > 0]) / 
                len(df) * 100
            ),
            "average_context_effectiveness": df["context_impact"].apply(
                lambda x: x.get("context_effectiveness", 0)
            ).mean(),
            "average_relevance_score": df.apply(
                lambda row: row.get("improvement_metrics", {}).get("relevance_correlation", {}).get("avg_similar_question_relevance", 0),
                axis=1
            ).mean()
        }
    
    # ============================================================================
    # OPTIONAL ENHANCEMENT METHODS - These don't affect existing functionality
    # ============================================================================
    
    def analyze_granular_concepts(self, solution_without: Dict, solution_with: Dict, 
                                similar_questions: List[Dict] = None) -> Dict[str, Any]:
        """
        OPTIONAL ENHANCEMENT: Analyze granular concept improvements
        Call this method separately for deeper analysis without affecting existing workflow
        """
        try:
            # Define concept categories for granular analysis
            concept_categories = {
                "mathematical_operations": ["derivative", "integral", "equation", "formula", "calculation", "solve", "compute"],
                "problem_solving_strategies": ["substitution", "elimination", "factoring", "approximation", "method", "approach"],
                "theoretical_concepts": ["theorem", "principle", "law", "definition", "axiom", "theory", "concept"],
                "practical_applications": ["real-world", "example", "case study", "scenario", "application", "use"],
                "visualization_aids": ["graph", "diagram", "chart", "figure", "plot", "visualization", "illustration"]
            }
            
            # Extract concepts from both solutions
            concepts_without = self._extract_solution_concepts(solution_without, concept_categories)
            concepts_with = self._extract_solution_concepts(solution_with, concept_categories)
            
            # Find new concepts added
            new_concepts = concepts_with - concepts_without
            
            # Categorize new concepts
            categorized_improvements = {}
            for category, keywords in concept_categories.items():
                categorized_improvements[category] = [
                    concept for concept in new_concepts 
                    if any(keyword in concept.lower() for keyword in keywords)
                ]
            
            # Analyze explanation depth
            depth_analysis = self._analyze_explanation_depth_enhancement(solution_without, solution_with)
            
            # Analyze methodology changes
            methodology_analysis = self._analyze_methodology_enhancement(solution_without, solution_with)
            
            return {
                "concept_categories_enhanced": categorized_improvements,
                "new_concepts_total": len(new_concepts),
                "concept_enrichment_ratio": len(concepts_with) / max(len(concepts_without), 1),
                "explanation_depth_analysis": depth_analysis,
                "methodology_enhancement": methodology_analysis,
                "granular_improvement_score": self._calculate_granular_improvement_score(
                    new_concepts, depth_analysis, methodology_analysis
                )
            }
            
        except Exception as e:
            self.logger.error(f"Error in granular concept analysis: {e}")
            return {"error": str(e), "analysis_completed": False}
    
    def _extract_solution_concepts(self, solution: Dict, concept_categories: Dict) -> set:
        """Extract concepts from solution for granular analysis"""
        concepts = set()
        
        # Extract from steps
        for step in solution.get("steps", []):
            step_text = step.get("step_description", "").lower()
            # Look for category keywords
            for category, keywords in concept_categories.items():
                for keyword in keywords:
                    if keyword in step_text:
                        concepts.add(keyword)
        
        # Extract from key concepts field
        for concept in solution.get("key_concepts", []):
            concepts.add(concept.lower())
        
        return concepts
    
    def _analyze_explanation_depth_enhancement(self, solution_without: Dict, solution_with: Dict) -> Dict:
        """Analyze explanation depth improvements"""
        def get_depth_metrics(solution):
            steps = solution.get("steps", [])
            total_words = sum(len(step.get("step_description", "").split()) for step in steps)
            
            # Count reasoning indicators
            reasoning_words = ["because", "since", "therefore", "thus", "hence", "so", "as a result"]
            reasoning_count = 0
            example_count = 0
            
            for step in steps:
                step_text = step.get("step_description", "").lower()
                reasoning_count += sum(1 for word in reasoning_words if word in step_text)
                if any(word in step_text for word in ["example", "for instance", "such as"]):
                    example_count += 1
            
            return {
                "total_words": total_words,
                "step_count": len(steps),
                "reasoning_indicators": reasoning_count,
                "example_usage": example_count,
                "avg_words_per_step": total_words / max(len(steps), 1)
            }
        
        metrics_without = get_depth_metrics(solution_without)
        metrics_with = get_depth_metrics(solution_with)
        
        return {
            "word_count_improvement": metrics_with["total_words"] - metrics_without["total_words"],
            "reasoning_improvement": metrics_with["reasoning_indicators"] - metrics_without["reasoning_indicators"],
            "example_usage_improvement": metrics_with["example_usage"] - metrics_without["example_usage"],
            "step_detail_improvement": metrics_with["avg_words_per_step"] - metrics_without["avg_words_per_step"],
            "overall_depth_score": self._calculate_depth_improvement_score(metrics_without, metrics_with)
        }
    
    def _analyze_methodology_enhancement(self, solution_without: Dict, solution_with: Dict) -> Dict:
        """Analyze methodology and approach improvements"""
        def extract_methodologies(solution):
            methods = set()
            method_keywords = {
                "algebraic": ["solve", "substitute", "eliminate", "factor", "expand"],
                "geometric": ["draw", "plot", "visualize", "diagram", "coordinate"],
                "analytical": ["analyze", "examine", "consider", "evaluate", "assess"],
                "computational": ["calculate", "compute", "determine", "numerical"],
                "conceptual": ["understand", "interpret", "meaning", "significance", "implies"]
            }
            
            for step in solution.get("steps", []):
                step_text = step.get("step_description", "").lower()
                for method_type, keywords in method_keywords.items():
                    if any(keyword in step_text for keyword in keywords):
                        methods.add(method_type)
            
            return methods
        
        methods_without = extract_methodologies(solution_without)
        methods_with = extract_methodologies(solution_with)
        
        return {
            "new_methodologies": list(methods_with - methods_without),
            "retained_methodologies": list(methods_without & methods_with),
            "methodology_diversity_improvement": len(methods_with) - len(methods_without),
            "sophistication_score": len(methods_with) + (2 * len(methods_with & {"analytical", "conceptual"}))
        }
    
    def _calculate_depth_improvement_score(self, metrics_without: Dict, metrics_with: Dict) -> float:
        """Calculate overall depth improvement score"""
        improvements = []
        
        # Normalize improvements to [-1, 1] range
        if metrics_without["total_words"] > 0:
            word_improvement = (metrics_with["total_words"] - metrics_without["total_words"]) / metrics_without["total_words"]
            improvements.append(min(1, max(-1, word_improvement)))
        
        reasoning_improvement = metrics_with["reasoning_indicators"] - metrics_without["reasoning_indicators"]
        improvements.append(min(1, max(-1, reasoning_improvement / 3)))
        
        example_improvement = metrics_with["example_usage"] - metrics_without["example_usage"]
        improvements.append(min(1, max(-1, example_improvement / 2)))
        
        return np.mean(improvements) if improvements else 0
    
    def _calculate_granular_improvement_score(self, new_concepts: set, depth_analysis: Dict, 
                                            methodology_analysis: Dict) -> float:
        """Calculate overall granular improvement score"""
        try:
            concept_score = min(1, len(new_concepts) / 5)  # Normalize concept additions
            depth_score = depth_analysis.get("overall_depth_score", 0)
            methodology_score = min(1, methodology_analysis.get("methodology_diversity_improvement", 0) / 3)
            
            # Weighted combination
            return (concept_score * 0.4 + depth_score * 0.4 + methodology_score * 0.2)
        except:
            return 0.0
    
    def track_error(self, error: Exception, stage: str, question_id: str = None) -> Dict[str, Any]:
        """
        OPTIONAL ENHANCEMENT: Track processing errors for analysis
        Call this when errors occur to build error analysis database
        """
        if not hasattr(self, 'error_database'):
            self.error_database = []
        
        error_record = {
            "timestamp": datetime.now().isoformat(),
            "error_type": type(error).__name__,
            "error_message": str(error),
            "processing_stage": stage,
            "question_id": question_id,
            "severity": self._assess_error_severity_optional(error, stage)
        }
        
        self.error_database.append(error_record)
        self.logger.warning(f"Error tracked for analysis: {error_record['error_type']} in {stage}")
        
        return error_record
    
    def _assess_error_severity_optional(self, error: Exception, stage: str) -> str:
        """Assess error severity for tracking"""
        error_message = str(error).lower()
        
        if stage in ["relevance_evaluation", "solution_generation"] or "api" in error_message:
            return "HIGH"
        elif "timeout" in error_message or "connection" in error_message:
            return "MEDIUM"
        else:
            return "LOW"
    
    def get_error_analysis(self) -> Dict[str, Any]:
        """
        OPTIONAL ENHANCEMENT: Get comprehensive error analysis
        Only works if track_error() has been used to collect error data
        """
        if not hasattr(self, 'error_database') or not self.error_database:
            return {
                "message": "No errors tracked - use track_error() method to collect data",
                "system_reliability_score": 1.0,
                "total_errors": 0
            }
        
        # Analyze error patterns
        error_types = {}
        stage_errors = {}
        severity_counts = {"HIGH": 0, "MEDIUM": 0, "LOW": 0}
        
        for error in self.error_database:
            error_type = error["error_type"]
            stage = error["processing_stage"]
            severity = error["severity"]
            
            error_types[error_type] = error_types.get(error_type, 0) + 1
            stage_errors[stage] = stage_errors.get(stage, 0) + 1
            severity_counts[severity] += 1
        
        # Calculate system reliability score
        total_errors = len(self.error_database)
        weighted_severity = severity_counts["HIGH"] * 3 + severity_counts["MEDIUM"] * 2 + severity_counts["LOW"] * 1
        max_possible = total_errors * 3
        reliability_score = max(0, 1 - (weighted_severity / max_possible)) if max_possible > 0 else 1.0
        
        return {
            "total_errors_tracked": total_errors,
            "error_by_type": error_types,
            "error_by_stage": stage_errors,
            "severity_distribution": severity_counts,
            "system_reliability_score": reliability_score,
            "most_common_error": max(error_types, key=error_types.get) if error_types else None,
            "most_problematic_stage": max(stage_errors, key=stage_errors.get) if stage_errors else None,
            "error_recommendations": self._generate_error_recommendations(error_types, stage_errors)
        }
    
    def _generate_error_recommendations(self, error_types: Dict, stage_errors: Dict) -> List[str]:
        """Generate recommendations based on error patterns"""
        recommendations = []
        
        if any("Connection" in error_type or "Timeout" in error_type for error_type in error_types):
            recommendations.append("Consider implementing retry logic with exponential backoff for network issues")
        
        if "JSONDecodeError" in error_types:
            recommendations.append("Add response validation before JSON parsing")
        
        if stage_errors.get("solution_comparison", 0) > 2:
            recommendations.append("Add input validation before solution comparison - multiple failures detected")
        
        if sum(error_types.values()) > 10:
            recommendations.append("High error count detected - consider implementing more robust error handling")
        
        return recommendations