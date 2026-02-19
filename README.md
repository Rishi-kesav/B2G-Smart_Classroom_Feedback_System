# Smart Classroom Feedback System

**AI-SDG Hackathon Project | SDG 4: Quality Education**

A web-based platform that improves conceptual understanding and classroom participation among Grade 9-12 STEM students through anonymous doubt submission and real-time analytics.

## 🎯 Problem Statement

Students often hesitate to ask doubts due to fear of embarrassment, leading to unresolved conceptual gaps. Teachers lack topic-level diagnostics and rely on overall assessment scores, missing specific areas needing reinforcement.

## 💡 Solution

A lightweight, web-based platform integrating:
- **Anonymous doubt submission** with psychological safety
- **Real-time topic-level analytics** for teachers
- **Targeted micro-remediation** based on identified weaknesses
- **8-week intervention tracking** with measurable outcomes

## 🚀 Features

### For Teachers
- Secure classroom session creation
- Real-time doubt monitoring
- Topic-wise diagnostic analytics
- Participation tracking
- Targeted remediation recommendations

### For Students
- Anonymous doubt submission
- Topic categorization
- Upvoting system for trending doubts
- Real-time classroom feed

## 🛠️ Technology Stack

- **Backend**: Python Flask, Socket.IO
- **Database**: MongoDB
- **Frontend**: HTML5, Bootstrap 5, JavaScript
- **Real-time**: WebSockets
- **Analytics**: Chart.js

## 📋 Installation

### Prerequisites
- Python 3.8+
- MongoDB
- pip

### Setup Steps

1. **Clone and Setup**
```bash
git clone <repository-url>
cd AI_SDG
```

2. **Install Dependencies**
```bash
pip install -r requirements.txt
```

3. **Setup MongoDB**
```bash
# Start MongoDB service
mongod
```

4. **Run the Application**
```bash
python app.py
```

5. **Access the Application**
- Open browser: `http://localhost:5000`
- Teacher Portal: `http://localhost:5000/teacher`
- Student Portal: `http://localhost:5000/student`

## 📊 Usage

### Teacher Workflow
1. Register/Login with institutional credentials
2. Create classroom session with grade and subject
3. Share session code with students
4. Monitor doubts in real-time
5. View analytics dashboard for insights
6. Implement targeted remediation

### Student Workflow
1. Enter session code and name
2. Submit doubts anonymously or with name
3. Categorize doubts by topic
4. Upvote relevant questions
5. View classroom doubt feed

## 📈 Analytics Dashboard

- **Topic Distribution**: Visual breakdown of doubt frequency by concept
- **Participation Metrics**: Student engagement tracking
- **Temporal Analysis**: Hourly doubt submission patterns
- **Weakness Identification**: High-frequency misconception alerts

## 🎯 Impact Measurement

### Baseline Metrics
- Doubt frequency per session
- Topic-wise error patterns
- Student comfort level surveys

### Success Indicators
- Increased participation rates
- Reduction in repeated conceptual errors
- Improvement in targeted reassessments
- Enhanced psychological safety scores

## 🔧 Configuration

Environment variables in `.env`:
```
FLASK_APP=app.py
FLASK_ENV=development
SECRET_KEY=your-secret-key
JWT_SECRET_KEY=jwt-secret-string
MONGODB_URI=mongodb://localhost:27017/
PORT=5000
```

## 🧪 Testing

The system includes:
- User authentication testing
- Real-time doubt submission
- Analytics generation
- Session management

## 📱 Browser Compatibility

- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Commit changes
4. Push to branch
5. Create Pull Request

## 📄 License

MIT License - see LICENSE file for details

## 🏆 AI-SDG Alignment

This project directly contributes to **SDG 4 (Quality Education)** by:
- Ensuring inclusive and equitable quality education
- Promoting lifelong learning opportunities
- Enhancing learning outcomes through technology
- Reducing educational barriers through psychological safety

## 👥 Team

AI-SDG Hackathon Participants

## 📞 Contact

For queries: [team-email@example.com]

---

**Transforming classroom feedback from passive observation to actionable, data-driven learning improvement.**
