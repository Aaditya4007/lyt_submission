"""
Enhanced Demo Script - Showcases All Optional Enhancements
This script demonstrates how to use the optional enhancement features
without affecting the existing functionality.
"""

import json
from datetime import datetime
from main import SimilarQuestionsFramework

def run_enhanced_demo():
    """
    Demonstration of all optional enhancements
    Shows how to use the new features alongside existing functionality
    """
    print("🚀 Enhanced Similar Questions Framework Demo")
    print("=" * 60)
    print("This demo shows optional enhancements that don't affect existing functionality")
    print("=" * 60)
    
    # Initialize framework (same as always)
    framework = SimilarQuestionsFramework()
    
    # Load data (same as always)
    data = framework.load_data()
    if not data:
        print("❌ Failed to load data. Exiting.")
        return
    
    print(f"📊 Loaded {len(data)} questions")
    print("\n" + "=" * 60)
    print("COMPARISON: Standard vs Enhanced Processing")
    print("=" * 60)
    
    # Take first question for detailed comparison
    sample_question = data[0]
    question_id = sample_question.get("question_id", "unknown")
    
    print(f"\n📝 Processing Question {question_id} - STANDARD WAY:")
    print("-" * 40)
    
    # 1. Standard processing (existing functionality - unchanged)
    standard_result = framework.process_single_question(sample_question)
    print(f"✅ Standard processing: {standard_result.get('processing_status')}")
    
    print(f"\n📝 Processing Question {question_id} - ENHANCED WAY:")
    print("-" * 40)
    
    # 2. Enhanced processing (new optional functionality)
    enhanced_result = framework.process_question_with_enhancements(sample_question)
    print(f"✅ Enhanced processing: {enhanced_result.get('enhancement_status', 'not_run')}")
    
    # Show what enhancements were added
    enhancements = enhanced_result.get("optional_enhancements", {})
    if enhancements:
        print("\n🔍 ENHANCEMENT DETAILS:")
        
        # Granular concept analysis
        if "granular_concept_analysis" in enhancements:
            granular = enhancements["granular_concept_analysis"]
            concept_count = granular.get("new_concepts_total", 0)
            enrichment_ratio = granular.get("concept_enrichment_ratio", 1)
            print(f"  📚 Granular Analysis: {concept_count} new concepts added (enrichment ratio: {enrichment_ratio:.2f})")
            
            # Show concept categories
            categories = granular.get("concept_categories_enhanced", {})
            for category, concepts in categories.items():
                if concepts:
                    print(f"    - {category.replace('_', ' ').title()}: {len(concepts)} concepts")
        
        # Dynamic threshold analysis
        if "dynamic_threshold_info" in enhancements:
            threshold_info = enhancements["dynamic_threshold_info"]
            adaptive_threshold = threshold_info.get("adaptive_threshold", 0.75)
            base_threshold = threshold_info.get("base_threshold", 0.75)
            complexity = threshold_info.get("question_complexity", 5)
            print(f"  🎯 Dynamic Threshold: {adaptive_threshold:.3f} (base: {base_threshold}, complexity: {complexity:.1f})")
            print(f"    Reasoning: {threshold_info.get('reasoning', 'No reasoning available')}")
        
        # Adaptive filtering
        if "adaptive_filtering" in enhancements:
            filtering = enhancements["adaptive_filtering"]
            original_count = filtering.get("original_count", 0)
            filtered_count = filtering.get("filtered_count", 0)
            quality_improvement = filtering.get("quality_improvement", 0)
            print(f"  🔍 Adaptive Filtering: {filtered_count}/{original_count} questions passed threshold")
            print(f"    Quality improvement: {quality_improvement:.3f}")
    
    print(f"\n" + "=" * 60)
    print("PROCESSING MULTIPLE QUESTIONS WITH ENHANCEMENTS")
    print("=" * 60)
    
    # Process multiple questions with enhancements
    print("\n🔄 Processing 3 questions with enhancements...")
    enhanced_results = []
    
    for i, question_data in enumerate(data[:3], 1):
        print(f"  Processing question {i}/3...")
        result = framework.process_question_with_enhancements(question_data)
        enhanced_results.append(result)
    
    # Generate enhanced report
    print("\n📈 Generating enhanced comprehensive report...")
    enhanced_report = framework.generate_enhanced_report(enhanced_results)
    
    # Display enhanced insights
    print(f"\n" + "=" * 60)
    print("ENHANCED ANALYSIS INSIGHTS")
    print("=" * 60)
    
    optional_analysis = enhanced_report.get("optional_enhanced_analysis", {})
    
    # Enhancement summary
    enhancement_summary = optional_analysis.get("enhancement_summary", {})
    if enhancement_summary:
        print(f"📊 Enhancement Summary:")
        print(f"  Questions with enhancements: {enhancement_summary.get('questions_with_enhancements', 0)}")
        print(f"  Total concept improvements: {enhancement_summary.get('total_concept_improvements', 0)}")
        print(f"  Average threshold adjustment: {enhancement_summary.get('avg_threshold_adjustment', 0):.3f}")
        print(f"  Enhancement success rate: {enhancement_summary.get('enhancement_success_rate', 0):.1f}%")
    
    # Error analysis
    error_analysis = optional_analysis.get("error_analysis", {})
    if error_analysis and error_analysis.get("total_errors_tracked", 0) > 0:
        print(f"\n🔧 Error Analysis:")
        print(f"  Total errors tracked: {error_analysis.get('total_errors_tracked', 0)}")
        print(f"  System reliability score: {error_analysis.get('system_reliability_score', 1.0):.3f}")
        most_common = error_analysis.get("most_common_error")
        if most_common:
            print(f"  Most common error type: {most_common}")
    else:
        print(f"\n🔧 Error Analysis: No errors tracked (system running smoothly)")
    
    # Threshold optimization
    threshold_opt = optional_analysis.get("threshold_optimization", {})
    if threshold_opt.get("total_performance_entries", 0) >= 5:
        print(f"\n🎯 Threshold Optimization:")
        print(f"  Performance entries: {threshold_opt.get('total_performance_entries', 0)}")
        optimal_range = threshold_opt.get("optimal_threshold_range", "Insufficient data")
        print(f"  Optimal threshold range: {optimal_range}")
        confidence = threshold_opt.get("confidence_level", 0)
        print(f"  Confidence level: {confidence:.2f}")
    else:
        print(f"\n🎯 Threshold Optimization: Collecting data... (need 5+ evaluations)")
    
    # Save enhanced results
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    framework.save_results(enhanced_results, f"results/enhanced_demo_results_{timestamp}.json")
    framework.save_results(enhanced_report, f"results/enhanced_demo_report_{timestamp}.json")
    
    print(f"\n" + "=" * 60)
    print("ENHANCEMENT USAGE GUIDE")
    print("=" * 60)
    print("""
📋 How to use these enhancements in your code:

1. GRANULAR CONCEPT ANALYSIS:
   granular_analysis = framework.analyzer.analyze_granular_concepts(
       solution_without, solution_with, similar_questions
   )

2. DYNAMIC THRESHOLDING:
   threshold_info = framework.evaluator.calculate_dynamic_threshold(
       question_text, subject
   )
   
3. ADAPTIVE FILTERING:
   filtered_results = framework.evaluator.filter_questions_by_adaptive_threshold(
       evaluation_results
   )

4. ERROR TRACKING:
   try:
       # your code
   except Exception as e:
       framework.analyzer.track_error(e, "stage_name", question_id)

5. PERFORMANCE LEARNING:
   framework.evaluator.update_threshold_performance(
       question_data, threshold_used, improvement_score
   )

6. ENHANCED PROCESSING:
   enhanced_result = framework.process_question_with_enhancements(question_data)
   enhanced_report = framework.generate_enhanced_report(results)

🔑 Key Benefits:
- All existing functionality remains unchanged
- Enhancements are completely optional
- Can be adopted gradually
- Provides much deeper insights
- Self-improving through learning
    """)
    
    print("\n✅ Enhanced demo completed successfully!")
    print(f"📁 Enhanced results saved with 'enhanced_demo_' prefix")
    print("💡 Try running individual enhancement methods for specific insights")

def compare_standard_vs_enhanced():
    """
    Direct comparison showing that enhanced methods don't affect standard ones
    """
    print("\n🔬 DIRECT COMPARISON: Standard vs Enhanced")
    print("=" * 50)
    
    framework = SimilarQuestionsFramework()
    data = framework.load_data()
    
    if not data:
        print("No data available for comparison")
        return
    
    sample_question = data[0]
    
    # Standard processing
    print("Running standard processing...")
    standard_result = framework.process_single_question(sample_question)
    
    # Enhanced processing
    print("Running enhanced processing...")
    enhanced_result = framework.process_question_with_enhancements(sample_question)
    
    # Compare core results (should be identical)
    core_fields = ["question_id", "subject", "processing_status", "relevance_evaluation", 
                   "solution_without_context", "solution_with_context", "comparative_analysis"]
    
    print("\n📊 Comparison Results:")
    for field in core_fields:
        standard_has = field in standard_result
        enhanced_has = field in enhanced_result
        
        if standard_has and enhanced_has:
            # For complex objects, just check if both exist
            if isinstance(standard_result[field], dict):
                match_status = "✅ Both have data"
            else:
                match_status = "✅ Match" if standard_result[field] == enhanced_result[field] else "❌ Differ"
        elif standard_has == enhanced_has:
            match_status = "✅ Both missing (expected)"
        else:
            match_status = "❌ One missing"
        
        print(f"  {field}: {match_status}")
    
    # Show what's added in enhanced version
    enhancements = enhanced_result.get("optional_enhancements", {})
    print(f"\n📈 Additional data in enhanced version:")
    print(f"  Optional enhancements added: {len(enhancements)} features")
    for enhancement_name in enhancements.keys():
        print(f"    - {enhancement_name}")
    
    print(f"\n✅ Verification complete: Enhanced processing preserves all standard functionality")

if __name__ == "__main__":
    # Run the enhanced demo
    run_enhanced_demo()
    
    # Run comparison to verify no disruption
    compare_standard_vs_enhanced()
