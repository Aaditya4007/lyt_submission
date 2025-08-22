"""
Test Runner for Similar Questions Evaluation Framework
Tests the system with sample data to validate functionality.
"""

import json
import logging
from main import SimilarQuestionsFramework
from datetime import datetime

def test_single_question():
    """Test framework with a single question"""
    print("🧪 Testing framework with single question...")
    
    # Initialize framework
    framework = SimilarQuestionsFramework()
    
    # Load sample data
    data = framework.load_data()
    if not data:
        print("❌ No data loaded for testing")
        return False
    
    # Test with first question
    sample_question = data[0]
    print(f"Testing with question ID: {sample_question.get('question_id')}")
    print(f"Subject: {sample_question.get('subject')}")
    
    # Process the question
    result = framework.process_single_question(sample_question)
    
    # Validate results
    if result.get("processing_status") == "completed":
        print("✅ Single question test passed!")
        
        # Check all required components
        required_components = [
            "relevance_evaluation",
            "solution_without_context", 
            "solution_with_context",
            "comparative_analysis"
        ]
        
        missing_components = []
        for component in required_components:
            if component not in result or not result[component]:
                missing_components.append(component)
        
        if missing_components:
            print(f"⚠️  Missing components: {missing_components}")
            return False
        else:
            print("✅ All required components present!")
            return True
    else:
        print(f"❌ Single question test failed: {result.get('error', 'Unknown error')}")
        return False

def test_batch_processing():
    """Test framework with multiple questions"""
    print("\\n🧪 Testing batch processing...")
    
    framework = SimilarQuestionsFramework()
    data = framework.load_data()
    
    if len(data) < 3:
        print("❌ Insufficient data for batch testing")
        return False
    
    # Process small batch
    batch_results = framework.process_dataset(data[:3])
    
    successful_count = len([r for r in batch_results if r.get("processing_status") == "completed"])
    
    print(f"Processed {len(batch_results)} questions")
    print(f"Successful: {successful_count}")
    print(f"Success rate: {successful_count/len(batch_results)*100:.1f}%")
    
    if successful_count >= 2:  # At least 2/3 should succeed
        print("✅ Batch processing test passed!")
        return True
    else:
        print("❌ Batch processing test failed!")
        return False

def test_report_generation():
    """Test comprehensive report generation"""
    print("\\n🧪 Testing report generation...")
    
    framework = SimilarQuestionsFramework()
    data = framework.load_data()
    
    # Process minimal sample
    results = framework.process_dataset(data[:2])
    
    # Generate report
    report = framework.generate_comprehensive_report(results)
    
    # Validate report structure
    required_sections = [
        "framework_summary",
        "quantifiable_metrics", 
        "key_insights",
        "production_recommendations"
    ]
    
    missing_sections = []
    for section in required_sections:
        if section not in report:
            missing_sections.append(section)
    
    if missing_sections:
        print(f"❌ Report test failed - missing sections: {missing_sections}")
        return False
    else:
        print("✅ Report generation test passed!")
        return True

def test_component_integration():
    """Test integration between components"""
    print("\\n🧪 Testing component integration...")
    
    try:
        from similar_question_evaluator import SimilarQuestionEvaluator
        from solution_builder import SolutionBuilder
        from comparative_analyzer import ComparativeAnalyzer
        
        # Test individual components
        evaluator = SimilarQuestionEvaluator()
        builder = SolutionBuilder()
        analyzer = ComparativeAnalyzer()
        
        print("✅ All components imported successfully!")
        
        # Test basic functionality
        data = json.load(open("similar_question_data.json"))
        sample_q = data[0]
        
        question_text = sample_q.get("question_text")
        similar_questions = sample_q.get("similar_questions", [])
        subject = sample_q.get("subject")
        
        # Test evaluator
        relevance = evaluator.evaluate_relevance(question_text, similar_questions[:1], subject)
        if relevance.get("overall_score") is not None:
            print("✅ Evaluator component working!")
        else:
            print("❌ Evaluator component failed!")
            return False
        
        # Test solution builder
        solution_without = builder.build_solution_without_context(question_text, subject)
        solution_with = builder.build_solution_with_context(question_text, similar_questions[:1], subject)
        
        if solution_without.get("approach") and solution_with.get("approach"):
            print("✅ Solution builder component working!")
        else:
            print("❌ Solution builder component failed!")
            return False
        
        # Test analyzer
        comparison = analyzer.compare_solutions(sample_q, solution_without, solution_with, relevance)
        if comparison.get("improvement_metrics"):
            print("✅ Analyzer component working!")
        else:
            print("❌ Analyzer component failed!")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Component integration test failed: {e}")
        return False

def run_all_tests():
    """Run all tests and provide summary"""
    print("🧪 RUNNING COMPREHENSIVE FRAMEWORK TESTS")
    print("=" * 60)
    
    tests = [
        ("Component Integration", test_component_integration),
        ("Single Question Processing", test_single_question),
        ("Batch Processing", test_batch_processing),
        ("Report Generation", test_report_generation)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\\n🔄 Running {test_name} test...")
        try:
            success = test_func()
            results.append((test_name, success))
        except Exception as e:
            print(f"❌ {test_name} test failed with exception: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\\n" + "=" * 60)
    print("🧪 TEST RESULTS SUMMARY")
    print("=" * 60)
    
    passed = 0
    for test_name, success in results:
        status = "✅ PASSED" if success else "❌ FAILED"
        print(f"{test_name}: {status}")
        if success:
            passed += 1
    
    success_rate = passed / len(results) * 100
    print(f"\\nOverall Success Rate: {success_rate:.1f}% ({passed}/{len(results)} tests passed)")
    
    if success_rate == 100:
        print("🎉 ALL TESTS PASSED - FRAMEWORK READY FOR EVALUATION!")
    elif success_rate >= 75:
        print("⚠️  MOST TESTS PASSED - MINOR ISSUES TO ADDRESS")
    else:
        print("❌ MULTIPLE FAILURES - FRAMEWORK NEEDS DEBUGGING")
    
    return success_rate

if __name__ == "__main__":
    run_all_tests()

