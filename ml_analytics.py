import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import StandardScaler
from collections import Counter
import json

class ConceptualWeaknessAnalyzer:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(max_features=100, stop_words='english')
        self.scaler = StandardScaler()
        
    def analyze_conceptual_patterns(self, doubts_data):
        """
        Analyze doubts to identify high-frequency conceptual weaknesses
        """
        if not doubts_data:
            return {"error": "No data provided"}
        
        df = pd.DataFrame(doubts_data)
        
        # Topic frequency analysis
        topic_analysis = self._analyze_topic_frequency(df)
        
        # Temporal pattern analysis
        temporal_analysis = self._analyze_temporal_patterns(df)
        
        # Text clustering for conceptual grouping
        conceptual_clusters = self._cluster_concepts(df)
        
        # Weakness severity scoring
        weakness_scores = self._calculate_weakness_scores(df)
        
        return {
            "topic_analysis": topic_analysis,
            "temporal_analysis": temporal_analysis,
            "conceptual_clusters": conceptual_clusters,
            "weakness_scores": weakness_scores,
            "recommendations": self._generate_recommendations(weakness_scores)
        }
    
    def _analyze_topic_frequency(self, df):
        """Analyze frequency of doubts by topic"""
        topic_counts = df['topic'].value_counts().to_dict()
        total_doubts = len(df)
        
        topic_percentages = {topic: (count/total_doubts)*100 
                           for topic, count in topic_counts.items()}
        
        # Identify high-frequency topics (>15% of total doubts)
        high_frequency_topics = {topic: {"count": count, "percentage": pct}
                                for topic, count, pct in 
                                [(t, topic_counts[t], topic_percentages[t]) 
                                 for t in topic_counts if topic_percentages[t] > 15]}
        
        return {
            "topic_counts": topic_counts,
            "topic_percentages": topic_percentages,
            "high_frequency_topics": high_frequency_topics,
            "total_doubts": total_doubs
        }
    
    def _analyze_temporal_patterns(self, df):
        """Analyze temporal patterns in doubt submission"""
        if 'created_at' not in df.columns:
            return {"error": "No timestamp data"}
        
        # Convert to datetime if needed
        df['hour'] = pd.to_datetime(df['created_at']).dt.hour
        df['day_of_week'] = pd.to_datetime(df['created_at']).dt.dayofweek
        
        hourly_distribution = df['hour'].value_counts().sort_index().to_dict()
        daily_distribution = df['day_of_week'].value_counts().sort_index().to_dict()
        
        # Peak hours identification
        peak_hours = sorted(hourly_distribution.items(), key=lambda x: x[1], reverse=True)[:3]
        
        return {
            "hourly_distribution": hourly_distribution,
            "daily_distribution": daily_distribution,
            "peak_hours": peak_hours,
            "insights": self._generate_temporal_insights(peak_hours)
        }
    
    def _cluster_concepts(self, df):
        """Cluster similar doubts using text analysis"""
        if len(df) < 3:
            return {"error": "Insufficient data for clustering"}
        
        try:
            # Prepare text data
            texts = df['doubt_text'].fillna('').tolist()
            
            # Vectorize text
            tfidf_matrix = self.vectorizer.fit_transform(texts)
            
            # Perform clustering
            n_clusters = min(5, len(df) // 2)  # Adaptive cluster count
            kmeans = KMeans(n_clusters=n_clusters, random_state=42)
            cluster_labels = kmeans.fit_predict(tfidf_matrix)
            
            # Analyze clusters
            clusters = {}
            for i in range(n_clusters):
                cluster_indices = np.where(cluster_labels == i)[0]
                cluster_texts = [texts[idx] for idx in cluster_indices]
                cluster_topics = df.iloc[cluster_indices]['topic'].tolist()
                
                # Most common topic in cluster
                common_topic = Counter(cluster_topics).most_common(1)[0][0] if cluster_topics else "Unknown"
                
                clusters[f"cluster_{i}"] = {
                    "size": len(cluster_indices),
                    "common_topic": common_topic,
                    "sample_doubts": cluster_texts[:3],  # First 3 doubts as samples
                    "keywords": self._extract_cluster_keywords(tfidf_matrix, cluster_indices)
                }
            
            return clusters
            
        except Exception as e:
            return {"error": f"Clustering failed: {str(e)}"}
    
    def _extract_cluster_keywords(self, tfidf_matrix, cluster_indices):
        """Extract important keywords for a cluster"""
        cluster_matrix = tfidf_matrix[cluster_indices]
        mean_scores = np.mean(cluster_matrix.toarray(), axis=0)
        
        feature_names = self.vectorizer.get_feature_names_out()
        keyword_scores = list(zip(feature_names, mean_scores))
        keyword_scores.sort(key=lambda x: x[1], reverse=True)
        
        return [keyword for keyword, score in keyword_scores[:5]]
    
    def _calculate_weakness_scores(self, df):
        """Calculate weakness severity scores for topics"""
        topic_scores = {}
        
        for topic in df['topic'].unique():
            topic_data = df[df['topic'] == topic]
            
            # Factors for weakness scoring
            frequency = len(topic_data) / len(df)  # Relative frequency
            upvotes = topic_data['upvotes'].mean() if 'upvotes' in topic_data.columns else 0
            unique_students = topic_data['student_id'].nunique() if 'student_id' in topic_data.columns else 1
            
            # Calculate composite score (0-100)
            score = min(100, (frequency * 50) + (upvotes * 10) + (unique_students * 5))
            
            topic_scores[topic] = {
                "weakness_score": round(score, 2),
                "frequency": frequency,
                "avg_upvotes": upvotes,
                "unique_students": unique_students,
                "severity": self._classify_severity(score)
            }
        
        return topic_scores
    
    def _classify_severity(self, score):
        """Classify weakness severity"""
        if score >= 70:
            return "Critical"
        elif score >= 50:
            return "High"
        elif score >= 30:
            return "Medium"
        else:
            return "Low"
    
    def _generate_temporal_insights(self, peak_hours):
        """Generate insights from temporal analysis"""
        insights = []
        
        if peak_hours:
            peak_hour = peak_hours[0][0]
            if 9 <= peak_hour <= 11:
                insights.append("High doubt activity during morning sessions")
            elif 14 <= peak_hour <= 16:
                insights.append("Peak confusion during afternoon classes")
            elif peak_hour >= 18:
                insights.append("Students struggling with homework/review")
        
        return insights
    
    def _generate_recommendations(self, weakness_scores):
        """Generate actionable recommendations based on weakness analysis"""
        recommendations = []
        
        # Sort topics by weakness score
        sorted_topics = sorted(weakness_scores.items(), 
                             key=lambda x: x[1]['weakness_score'], reverse=True)
        
        for topic, data in sorted_topics[:3]:  # Top 3 weakest topics
            severity = data['severity']
            
            if severity == "Critical":
                recommendations.append({
                    "topic": topic,
                    "priority": "Immediate",
                    "action": f"Schedule dedicated remediation session for {topic}",
                    "resources": "Provide additional practice problems and one-on-one support"
                })
            elif severity == "High":
                recommendations.append({
                    "topic": topic,
                    "priority": "High",
                    "action": f"Incorporate {topic} review in next lesson",
                    "resources": "Prepare targeted worksheets and concept maps"
                })
            else:
                recommendations.append({
                    "topic": topic,
                    "priority": "Medium",
                    "action": f"Monitor {topic} understanding in upcoming classes",
                    "resources": "Include formative assessments on this topic"
                })
        
        return recommendations

class InterventionTracker:
    def __init__(self):
        self.baseline_data = {}
        self.intervention_data = {}
    
    def set_baseline(self, session_id, metrics):
        """Set baseline metrics before intervention"""
        self.baseline_data[session_id] = {
            "participation_rate": metrics.get("participation_rate", 0),
            "doubt_frequency": metrics.get("doubt_frequency", 0),
            "topic_distribution": metrics.get("topic_distribution", {}),
            "comfort_level": metrics.get("comfort_level", 0),
            "timestamp": pd.Timestamp.now()
        }
    
    def track_progress(self, session_id, week_number, metrics):
        """Track progress during 8-week intervention"""
        if session_id not in self.intervention_data:
            self.intervention_data[session_id] = {}
        
        self.intervention_data[session_id][week_number] = {
            "participation_rate": metrics.get("participation_rate", 0),
            "doubt_frequency": metrics.get("doubt_frequency", 0),
            "topic_distribution": metrics.get("topic_distribution", {}),
            "comfort_level": metrics.get("comfort_level", 0),
            "improvement_score": self._calculate_improvement(session_id, metrics),
            "timestamp": pd.Timestamp.now()
        }
    
    def _calculate_improvement(self, session_id, current_metrics):
        """Calculate improvement score compared to baseline"""
        if session_id not in self.baseline_data:
            return 0
        
        baseline = self.baseline_data[session_id]
        
        # Calculate percentage improvements
        participation_improvement = ((current_metrics.get("participation_rate", 0) - 
                                   baseline["participation_rate"]) / 
                                  max(baseline["participation_rate"], 1)) * 100
        
        comfort_improvement = ((current_metrics.get("comfort_level", 0) - 
                              baseline["comfort_level"]) / 
                             max(baseline["comfort_level"], 1)) * 100
        
        # Weighted average improvement score
        improvement_score = (participation_improvement * 0.6 + comfort_improvement * 0.4)
        
        return round(improvement_score, 2)
    
    def generate_progress_report(self, session_id):
        """Generate comprehensive progress report"""
        if session_id not in self.intervention_data:
            return {"error": "No intervention data found"}
        
        baseline = self.baseline_data.get(session_id, {})
        intervention_data = self.intervention_data[session_id]
        
        # Calculate overall trends
        weeks = sorted(intervention_data.keys())
        participation_trend = [intervention_data[week]["participation_rate"] for week in weeks]
        comfort_trend = [intervention_data[week]["comfort_level"] for week in weeks]
        improvement_scores = [intervention_data[week]["improvement_score"] for week in weeks]
        
        return {
            "baseline_metrics": baseline,
            "weekly_progress": intervention_data,
            "trends": {
                "participation_trend": participation_trend,
                "comfort_trend": comfort_trend,
                "improvement_scores": improvement_scores
            },
            "summary": {
                "total_weeks": len(weeks),
                "average_improvement": np.mean(improvement_scores) if improvement_scores else 0,
                "peak_improvement_week": weeks[np.argmax(improvement_scores)] if improvement_scores else None,
                "overall_success": self._evaluate_success(improvement_scores)
            }
        }
    
    def _evaluate_success(self, improvement_scores):
        """Evaluate overall intervention success"""
        if not improvement_scores:
            return "Insufficient data"
        
        avg_improvement = np.mean(improvement_scores)
        final_improvement = improvement_scores[-1] if improvement_scores else 0
        
        if avg_improvement >= 20 and final_improvement >= 15:
            return "Highly Successful"
        elif avg_improvement >= 10 and final_improvement >= 5:
            return "Moderately Successful"
        elif avg_improvement >= 0:
            return "Limited Success"
        else:
            return "Needs Revision"
