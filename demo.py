"""
Demo Script - Quick demonstration of the Similar Questions Evaluation Framework
Shows the framework in action with sample questions.
"""

import json
from main import SimilarQuestionsFramework

def run_demo():
    """Run a quick demo of the framework"""
    print("🎬 SIMILAR QUESTIONS EVALUATION FRAMEWORK DEMO")
    print("=" * 60)
    
    # Initialize framework
    print("🚀 Initializing framework...")
    framework = SimilarQuestionsFramework()
    
    # Load data
    print("📊 Loading dataset...")
    data = framework.load_data()
    print(f"Loaded {len(data)} questions")
    
    # Show dataset overview
    subjects = {}
    for q in data:
        subject = q.get('subject', 'Unknown')
        subjects[subject] = subjects.get(subject, 0) + 1
    
    print("\\n📚 Subject Distribution:")
    for subject, count in subjects.items():
        print(f"  {subject}: {count} questions")
    
    # Demo with first question
    demo_question = data[0]
    print(f"\\n🎯 Demo Question:")
    print(f"ID: {demo_question.get('question_id')}")
    print(f"Subject: {demo_question.get('subject')}")
    print(f"Similar Questions Available: {len(demo_question.get('similar_questions', []))}")
    print(f"Question Preview: {demo_question.get('question_text', '')[:150]}...")
    
    print("\\n🔄 Processing demo question through complete framework...")
    
    # Process the question
    result = framework.process_single_question(demo_question)
    
    if result.get("processing_status") == "completed":
        print("✅ Demo question processed successfully!")
        
        # Show relevance evaluation
        relevance = result.get("relevance_evaluation", {})
        print(f"\\n📊 Relevance Evaluation Results:")
        print(f"Overall Relevance Score: {relevance.get('overall_score', 0):.2f}/10")
        
        dimension_scores = relevance.get('dimension_scores', {})
        for dim, score in dimension_scores.items():
            print(f"  {dim.replace('_', ' ').title()}: {score:.2f}/10")
        
        # Show solution comparison
        comp_analysis = result.get("comparative_analysis", {})
        solution_comparison = comp_analysis.get('solution_comparison', {})
        
        print(f"\\n🔄 Solution Quality Comparison:")
        for metric, data in solution_comparison.items():
            if isinstance(data, dict) and 'improvement' in data:
                improvement = data.get('improvement', 0)
                without_score = data.get('without_context', 0)
                with_score = data.get('with_context', 0)
                print(f"  {metric.replace('_', ' ').title()}:")
                print(f"    Without Context: {without_score:.2f}")
                print(f"    With Context: {with_score:.2f}")
                print(f"    Improvement: {improvement:+.2f}")
        
        # Show recommendations
        recommendations = comp_analysis.get('recommendations', [])
        print(f"\\n💡 Framework Recommendations:")
        for i, rec in enumerate(recommendations, 1):
            print(f"  {i}. {rec}")
        
        # Context impact analysis
        context_impact = comp_analysis.get('context_impact', {})
        effectiveness = context_impact.get('context_effectiveness', 0)
        print(f"\\n🎯 Context Effectiveness: {effectiveness:.2f}/10")
        
        usage_stats = context_impact.get('similar_question_usage', {})
        total_available = usage_stats.get('total_available', 0)
        actually_used = usage_stats.get('actually_used', 0)
        print(f"Similar Questions Usage: {actually_used}/{total_available}")
        
    else:
        print(f"❌ Demo failed: {result.get('error', 'Unknown error')}")
        return
    
    print("\\n" + "=" * 60)
    print("🎉 DEMO COMPLETED SUCCESSFULLY!")
    print("=" * 60)
    print("\\n📋 What this demo showed:")
    print("✅ Multi-dimensional relevance evaluation")
    print("✅ Solution generation with and without context") 
    print("✅ Quantifiable improvement measurement")
    print("✅ Actionable recommendations generation")
    print("✅ Production-ready error handling")
    
    print("\\n🚀 Ready for full dataset processing!")
    print("Run 'python main.py' for complete analysis")
    print("Open 'analysis_notebook.ipynb' for interactive exploration")

if __name__ == "__main__":
    run_demo()

