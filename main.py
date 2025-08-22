"""
Main Application - Similar Questions Evaluation Framework
Orchestrates all components to fulfill the assignment requirements.
"""

import json
import logging
import os
from datetime import datetime
from typing import Dict, List, Any
import pandas as pd

from similar_question_evaluator import SimilarQuestionEvaluator
from solution_builder import SolutionBuilder
from comparative_analyzer import ComparativeAnalyzer

class SimilarQuestionsFramework:
    def __init__(self):
        """Initialize the complete framework"""
        self.setup_logging()
        self.evaluator = SimilarQuestionEvaluator()
        self.solution_builder = SolutionBuilder()
        self.analyzer = ComparativeAnalyzer()
        self.logger = logging.getLogger(__name__)
        
        # Create results directory
        os.makedirs("results", exist_ok=True)
        os.makedirs("logs", exist_ok=True)
    
    def setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(f'logs/framework_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log', encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
    
    def load_data(self, filepath: str = "similar_question_data.json") -> List[Dict]:
        """Load the question data"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            self.logger.info(f"Loaded {len(data)} questions from {filepath}")
            return data
        except Exception as e:
            self.logger.error(f"Error loading data: {e}")
            return []
    
    def process_single_question(self, question_data: Dict) -> Dict[str, Any]:
        """Process a single question through the complete framework"""
        question_id = question_data.get("question_id")
        question_text = question_data.get("question_text")
        subject = question_data.get("subject")
        similar_questions = question_data.get("similar_questions", [])
        
        self.logger.info(f"Processing question {question_id} ({subject})")
        
        results = {
            "question_id": question_id,
            "subject": subject,
            "timestamp": datetime.now().isoformat(),
            "relevance_evaluation": None,
            "solution_without_context": None,
            "solution_with_context": None,
            "comparative_analysis": None,
            "processing_status": "started"
        }
        
        try:
            # Step 1: Evaluate relevance of similar questions
            self.logger.info(f"Evaluating relevance for question {question_id}")
            results["relevance_evaluation"] = self.evaluator.evaluate_relevance(
                question_text, similar_questions, subject
            )
            
            # Step 2: Generate solution without context
            self.logger.info(f"Generating solution without context for question {question_id}")
            results["solution_without_context"] = self.solution_builder.build_solution_without_context(
                question_text, subject
            )
            
            # Step 3: Generate solution with context
            self.logger.info(f"Generating solution with context for question {question_id}")
            results["solution_with_context"] = self.solution_builder.build_solution_with_context(
                question_text, similar_questions, subject
            )
            
            # Step 4: Comparative analysis
            self.logger.info(f"Performing comparative analysis for question {question_id}")
            results["comparative_analysis"] = self.analyzer.compare_solutions(
                question_data,
                results["solution_without_context"],
                results["solution_with_context"],
                results["relevance_evaluation"]
            )
            
            results["processing_status"] = "completed"
            self.logger.info(f"Successfully processed question {question_id}")
            
        except Exception as e:
            self.logger.error(f"Error processing question {question_id}: {e}")
            results["processing_status"] = "failed"
            results["error"] = str(e)
        
        return results
    
    def process_dataset(self, data: List[Dict], sample_size: int = None) -> List[Dict]:
        """Process the entire dataset or a sample"""
        if sample_size:
            data = data[:sample_size]
            self.logger.info(f"Processing sample of {sample_size} questions")
        else:
            self.logger.info(f"Processing full dataset of {len(data)} questions")
        
        all_results = []
        
        for i, question_data in enumerate(data, 1):
            self.logger.info(f"Processing question {i}/{len(data)}")
            result = self.process_single_question(question_data)
            all_results.append(result)
            
            # Save intermediate results every 10 questions
            if i % 10 == 0:
                self.save_results(all_results, f"results/intermediate_results_{i}.json")
        
        return all_results
    
    def save_results(self, results: List[Dict], filepath: str):
        """Save results to file"""
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(results, f, indent=2, ensure_ascii=False)
            self.logger.info(f"Results saved to {filepath}")
        except Exception as e:
            self.logger.error(f"Error saving results: {e}")
    
    def generate_comprehensive_report(self, results: List[Dict]) -> Dict[str, Any]:
        """Generate comprehensive analysis report"""
        
        # Calculate aggregate metrics
        aggregate_report = self.analyzer.generate_aggregate_report()
        quantifiable_metrics = self.analyzer.get_quantifiable_metrics()
        
        # Performance summary
        successful_results = [r for r in results if r.get("processing_status") == "completed"]
        
        report = {
            "framework_summary": {
                "total_questions_processed": len(results),
                "successful_evaluations": len(successful_results),
                "success_rate": len(successful_results) / len(results) * 100 if results else 0,
                "processing_timestamp": datetime.now().isoformat()
            },
            "quantifiable_metrics": quantifiable_metrics,
            "aggregate_analysis": aggregate_report,
            "subject_breakdown": self._analyze_subject_performance(successful_results),
            "key_insights": self._extract_key_insights(successful_results),
            "production_recommendations": self._generate_production_recommendations(successful_results)
        }
        
        return report
    
    def _analyze_subject_performance(self, results: List[Dict]) -> Dict[str, Any]:
        """Analyze performance by subject"""
        subject_performance = {}
        
        for result in results:
            subject = result.get("subject")
            if subject not in subject_performance:
                subject_performance[subject] = {
                    "count": 0,
                    "avg_relevance_scores": [],
                    "improvement_indicators": []
                }
            
            subject_performance[subject]["count"] += 1
            
            # Extract relevance score
            relevance_score = result.get("relevance_evaluation", {}).get("overall_score", 0)
            subject_performance[subject]["avg_relevance_scores"].append(relevance_score)
            
            # Extract improvement indicator
            comp_analysis = result.get("comparative_analysis", {})
            improvement_metrics = comp_analysis.get("improvement_metrics", {})
            subject_performance[subject]["improvement_indicators"].append(improvement_metrics)
        
        # Calculate averages
        for subject in subject_performance:
            scores = subject_performance[subject]["avg_relevance_scores"]
            subject_performance[subject]["avg_relevance_score"] = sum(scores) / len(scores) if scores else 0
        
        return subject_performance
    
    def _extract_key_insights(self, results: List[Dict]) -> List[str]:
        """Extract key insights from the analysis"""
        insights = []
        
        if not results:
            return ["No successful results to analyze"]
        
        # Relevance vs Improvement correlation
        relevance_scores = []
        improvement_scores = []
        
        for result in results:
            rel_score = result.get("relevance_evaluation", {}).get("overall_score", 0)
            comp_analysis = result.get("comparative_analysis", {})
            
            relevance_scores.append(rel_score)
            # Simple improvement indicator
            improvement_scores.append(1 if comp_analysis else 0)
        
        avg_relevance = sum(relevance_scores) / len(relevance_scores)
        insights.append(f"Average relevance score across dataset: {avg_relevance:.2f}/10")
        
        # Context effectiveness insights
        context_effectiveness_scores = []
        for result in results:
            context_impact = result.get("comparative_analysis", {}).get("context_impact", {})
            effectiveness = context_impact.get("context_effectiveness", 0)
            context_effectiveness_scores.append(effectiveness)
        
        avg_effectiveness = sum(context_effectiveness_scores) / len(context_effectiveness_scores)
        insights.append(f"Average context effectiveness: {avg_effectiveness:.2f}/10")
        
        return insights
    
    def _generate_production_recommendations(self, results: List[Dict]) -> List[str]:
        """Generate recommendations for production deployment"""
        recommendations = [
            "Implement real-time relevance evaluation before using similar questions",
            "Set minimum relevance threshold of 7.0 for production use",
            "Monitor solution quality improvements continuously",
            "Implement A/B testing framework for context vs no-context solutions",
            "Create feedback loop to improve similar question selection",
            "Implement caching for frequently evaluated question patterns"
        ]
        
        return recommendations
    
    # ============================================================================
    # OPTIONAL ENHANCEMENT METHODS - These don't affect existing functionality
    # ============================================================================
    
    def process_question_with_enhancements(self, question_data: Dict) -> Dict[str, Any]:
        """
        OPTIONAL ENHANCEMENT: Process a question with all enhancements enabled
        This is a completely separate method that doesn't affect process_single_question
        """
        # First, run the standard processing (unchanged)
        standard_results = self.process_single_question(question_data)
        
        # If standard processing failed, return as-is
        if standard_results.get("processing_status") != "completed":
            return standard_results
        
        # Add enhancements as additional data
        enhanced_results = standard_results.copy()
        enhanced_results["optional_enhancements"] = {}
        
        try:
            # Enhancement 1: Granular concept analysis
            if ("solution_without_context" in standard_results and 
                "solution_with_context" in standard_results):
                
                granular_analysis = self.analyzer.analyze_granular_concepts(
                    standard_results["solution_without_context"],
                    standard_results["solution_with_context"],
                    question_data.get("similar_questions", [])
                )
                enhanced_results["optional_enhancements"]["granular_concept_analysis"] = granular_analysis
            
            # Enhancement 2: Dynamic threshold analysis
            if "question_text" in question_data and "subject" in question_data:
                threshold_info = self.evaluator.calculate_dynamic_threshold(
                    question_data["question_text"], 
                    question_data["subject"]
                )
                enhanced_results["optional_enhancements"]["dynamic_threshold_info"] = threshold_info
                
                # Apply adaptive filtering to existing relevance results
                if "relevance_evaluation" in standard_results:
                    filtered_results = self.evaluator.filter_questions_by_adaptive_threshold(
                        standard_results["relevance_evaluation"]
                    )
                    enhanced_results["optional_enhancements"]["adaptive_filtering"] = filtered_results
            
            # Enhancement 3: Update performance history for learning
            if "comparative_analysis" in standard_results:
                improvement_score = self._calculate_improvement_score_for_threshold_learning(
                    standard_results["comparative_analysis"]
                )
                context_effectiveness = standard_results["comparative_analysis"].get("context_impact", {}).get("context_effectiveness", 0)
                threshold_used = enhanced_results["optional_enhancements"].get("dynamic_threshold_info", {}).get("adaptive_threshold", 0.75)
                
                self.evaluator.update_threshold_performance(
                    question_data, threshold_used, improvement_score, context_effectiveness
                )
                
                enhanced_results["optional_enhancements"]["performance_update"] = {
                    "improvement_score": improvement_score,
                    "threshold_used": threshold_used,
                    "learning_updated": True
                }
            
            enhanced_results["enhancement_status"] = "completed"
            self.logger.info(f"Enhancements completed for question {question_data.get('question_id')}")
            
        except Exception as e:
            self.logger.error(f"Error in optional enhancements: {e}")
            enhanced_results["optional_enhancements"]["error"] = str(e)
            enhanced_results["enhancement_status"] = "partial"
            
            # Track the error using optional error tracking
            self.analyzer.track_error(e, "optional_enhancements", question_data.get("question_id"))
        
        return enhanced_results
    
    def _calculate_improvement_score_for_threshold_learning(self, comparative_analysis: Dict) -> float:
        """Calculate improvement score for threshold learning (simplified version)"""
        try:
            improvement_metrics = comparative_analysis.get("improvement_metrics", {})
            
            # Extract basic improvement indicators
            concept_improvement = improvement_metrics.get("concept_coverage", {}).get("additional_concepts", 0)
            step_improvement = improvement_metrics.get("solution_length_change", {}).get("step_count_change", 0)
            
            # Simple scoring: normalize and combine
            concept_score = min(1, max(-1, concept_improvement / 3))  # Normalize
            step_score = min(1, max(-1, step_improvement / 5))        # Normalize
            
            return (concept_score + step_score) / 2
            
        except Exception:
            return 0.0
    
    def generate_enhanced_report(self, enhanced_results: List[Dict]) -> Dict[str, Any]:
        """
        OPTIONAL ENHANCEMENT: Generate report with all optional enhancements included
        Use this instead of generate_comprehensive_report to see enhanced insights
        """
        # Start with the standard report (completely unchanged)
        standard_report = self.generate_comprehensive_report(enhanced_results)
        
        # Add enhanced analysis as additional section
        enhanced_report = standard_report.copy()
        enhanced_report["optional_enhanced_analysis"] = {}
        
        try:
            # Collect enhancement data from results
            enhancement_summary = self._summarize_enhancements(enhanced_results)
            enhanced_report["optional_enhanced_analysis"]["enhancement_summary"] = enhancement_summary
            
            # Error analysis (if any errors were tracked)
            error_analysis = self.analyzer.get_error_analysis()
            enhanced_report["optional_enhanced_analysis"]["error_analysis"] = error_analysis
            
            # Threshold optimization analysis (if performance data exists)
            threshold_analysis = self.evaluator.get_threshold_optimization_report()
            enhanced_report["optional_enhanced_analysis"]["threshold_optimization"] = threshold_analysis
            
            # Adaptive filtering statistics
            filtering_stats = self.evaluator.get_adaptive_filtering_stats()
            enhanced_report["optional_enhanced_analysis"]["adaptive_filtering_stats"] = filtering_stats
            
            enhanced_report["report_type"] = "enhanced_with_optional_features"
            enhanced_report["enhancement_coverage"] = self._calculate_enhancement_coverage(enhanced_results)
            
        except Exception as e:
            self.logger.error(f"Error generating enhanced report: {e}")
            enhanced_report["optional_enhanced_analysis"]["error"] = str(e)
        
        return enhanced_report
    
    def _summarize_enhancements(self, results: List[Dict]) -> Dict[str, Any]:
        """Summarize the optional enhancements across all results"""
        enhancement_summary = {
            "questions_with_enhancements": 0,
            "granular_analysis_count": 0,
            "dynamic_threshold_count": 0,
            "adaptive_filtering_count": 0,
            "total_concept_improvements": 0,
            "avg_threshold_adjustment": 0,
            "enhancement_success_rate": 0
        }
        
        threshold_adjustments = []
        successful_enhancements = 0
        
        for result in results:
            enhancements = result.get("optional_enhancements", {})
            
            if enhancements:
                enhancement_summary["questions_with_enhancements"] += 1
                
                if result.get("enhancement_status") == "completed":
                    successful_enhancements += 1
                
                # Count specific enhancement types
                if "granular_concept_analysis" in enhancements:
                    enhancement_summary["granular_analysis_count"] += 1
                    
                    # Sum concept improvements
                    granular_data = enhancements["granular_concept_analysis"]
                    concept_count = granular_data.get("new_concepts_total", 0)
                    enhancement_summary["total_concept_improvements"] += concept_count
                
                if "dynamic_threshold_info" in enhancements:
                    enhancement_summary["dynamic_threshold_count"] += 1
                    
                    # Track threshold adjustments
                    threshold_info = enhancements["dynamic_threshold_info"]
                    adaptive_threshold = threshold_info.get("adaptive_threshold", 0.75)
                    base_threshold = threshold_info.get("base_threshold", 0.75)
                    adjustment = adaptive_threshold - base_threshold
                    threshold_adjustments.append(adjustment)
                
                if "adaptive_filtering" in enhancements:
                    enhancement_summary["adaptive_filtering_count"] += 1
        
        # Calculate averages
        if threshold_adjustments:
            enhancement_summary["avg_threshold_adjustment"] = np.mean(threshold_adjustments)
        
        if enhancement_summary["questions_with_enhancements"] > 0:
            enhancement_summary["enhancement_success_rate"] = (
                successful_enhancements / enhancement_summary["questions_with_enhancements"] * 100
            )
        
        return enhancement_summary
    
    def _calculate_enhancement_coverage(self, results: List[Dict]) -> Dict[str, float]:
        """Calculate what percentage of results have each enhancement"""
        total_results = len(results)
        if total_results == 0:
            return {}
        
        coverage = {
            "granular_analysis_coverage": 0,
            "dynamic_threshold_coverage": 0,
            "adaptive_filtering_coverage": 0,
            "error_tracking_coverage": 0
        }
        
        for result in results:
            enhancements = result.get("optional_enhancements", {})
            
            if "granular_concept_analysis" in enhancements:
                coverage["granular_analysis_coverage"] += 1
            if "dynamic_threshold_info" in enhancements:
                coverage["dynamic_threshold_coverage"] += 1
            if "adaptive_filtering" in enhancements:
                coverage["adaptive_filtering_coverage"] += 1
            if "error" not in enhancements:  # No errors = successful tracking
                coverage["error_tracking_coverage"] += 1
        
        # Convert to percentages
        for key in coverage:
            coverage[key] = (coverage[key] / total_results) * 100
        
        return coverage

def main():
    """Main execution function"""
    print("🚀 Starting Similar Questions Evaluation Framework")
    print("=" * 60)
    
    # Initialize framework
    framework = SimilarQuestionsFramework()
    
    # Load data
    data = framework.load_data()
    if not data:
        print("❌ Failed to load data. Exiting.")
        return
    
    print(f"📊 Loaded {len(data)} questions")
    
    # Process sample for demonstration (first 5 questions)
    print("\n🔄 Processing sample questions...")
    sample_results = framework.process_dataset(data, sample_size=5)
    
    # Generate comprehensive report
    print("\n📈 Generating comprehensive report...")
    report = framework.generate_comprehensive_report(sample_results)
    
    # Save results
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    framework.save_results(sample_results, f"results/sample_analysis_{timestamp}.json")
    framework.save_results(report, f"results/comprehensive_report_{timestamp}.json")
    
    # Display key metrics
    print("\n" + "=" * 60)
    print("📊 KEY QUANTIFIABLE METRICS")
    print("=" * 60)
    
    metrics = report.get("quantifiable_metrics", {})
    for metric, value in metrics.items():
        if isinstance(value, float):
            print(f"{metric.replace('_', ' ').title()}: {value:.2f}")
        else:
            print(f"{metric.replace('_', ' ').title()}: {value}")
    
    print("\n" + "=" * 60)
    print("🎯 FRAMEWORK SUMMARY")
    print("=" * 60)
    
    summary = report.get("framework_summary", {})
    for key, value in summary.items():
        if isinstance(value, float):
            print(f"{key.replace('_', ' ').title()}: {value:.2f}")
        else:
            print(f"{key.replace('_', ' ').title()}: {value}")
    
    print("\n✅ Framework execution completed successfully!")
    print(f"📁 Results saved in 'results/' directory")
    print(f"📋 Logs saved in 'logs/' directory")

if __name__ == "__main__":
    main()
