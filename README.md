# Fake Product Review Detection & Sentiment Analysis

## 📌 Project Overview

This project is a **web-based application** that detects **fake product reviews** and performs **sentiment analysis** using **Machine Learning (ML)** and **Natural Language Processing (NLP)** techniques. The system classifies reviews as **genuine or fake** and analyzes sentiment as **positive, negative, or neutral**, helping users make informed purchasing decisions and improving trust in e-commerce platforms.

The application supports **real-time review analysis**, manual review input, and product URL-based review extraction. It is built using a modern full-stack architecture with scalable backend services and efficient ML pipelines.

---

## 🎯 Objectives

* Detect fake or misleading product reviews
* Perform sentiment analysis on customer feedback
* Assign authenticity scores to reviews
* Provide real-time review analysis
* Improve transparency and trust in online marketplaces

---

## 🛠️ Tech Stack

### Frontend

* React.js
* JavaScript, HTML5, CSS3
* Tailwind CSS
* Axios
* Chart.js

### Backend

* FastAPI (Python)
* RESTful APIs
* JWT Authentication

### Machine Learning & NLP

* Scikit-learn (SVM, Logistic Regression)
* BERT (Transformers)
* NLTK
* TF-IDF Vectorizer
* TextBlob

### Database

* MongoDB

### Testing & DevOps

* PyTest, Postman
* Selenium, JMeter
* Docker & Docker Compose
* GitHub Actions / Jenkins

---

## ⚙️ System Architecture

The system follows a **modular architecture**:

* **Frontend** interacts with users and sends requests
* **Backend (FastAPI)** processes requests and manages ML inference
* **ML/NLP Module** performs fake review detection & sentiment analysis
* **MongoDB** stores users, reviews, and analysis results

---

## ✨ Key Features

* 🔐 Secure user authentication (JWT)
* 📝 Manual and URL-based review submission
* 🤖 Fake review detection using ML models
* 😊 Sentiment classification (Positive / Neutral / Negative)
* 📊 Authenticity scoring (0–100)
* 📈 Interactive dashboard and trend analysis
* ⚡ Real-time analysis with async APIs

---

## 📂 Project Structure

```
fake-review-detection/
│── backend/
│   ├── app/
│   │   ├── routes/
│   │   ├── models/
│   │   ├── services/
│   │   ├── ml_models/
│   │   └── main.py
│   └── requirements.txt
│
│── frontend/
│   ├── src/
│   ├── components/
│   ├── pages/
│   └── App.js
│
│── docker-compose.yml
│── README.md
```

---

## 🚀 Installation & Setup

### Prerequisites

* Python 3.9+
* Node.js 18+
* MongoDB
* Docker (optional)

### Backend Setup

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend Setup

```bash
cd frontend
npm install
npm start
```

### Docker Setup (Optional)

```bash
docker-compose up --build
```

---

## 🧪 Testing

* Unit Testing: PyTest
* API Testing: Postman
* UI Testing: Selenium
* Performance Testing: JMeter

---

## 📊 Performance

* Supports **100+ concurrent users**
* Average response time: **< 3 seconds**
* Scalable and asynchronous architecture

---

## 🔒 Security

* JWT-based authentication
* Password hashing using bcrypt
* Input validation with Pydantic
* Secure REST APIs (HTTPS-ready)

---

## 👩‍💻 Team Members

* **Niruta Kadel** – AI / ML Development
* **Lina Maharjan** – Backend Development
* **Roshani Shrestha** – Frontend Development
* **Presha Shrestha** – UI/UX Design
* **Niruta Karki** – QA & Testing

---

## 📌 Future Enhancements

* Multilingual review support
* Mobile application
* Advanced behavioral analysis
* Admin analytics dashboard
* Model auto-retraining

---

## 📄 License

This project is developed for academic purposes as part of the **Bachelor of Computer Science (Hons)** Capstone Project at **IIMS College**, affiliated with **Taylor’s University, Malaysia**.

---

## 📬 Contact

For queries or collaboration, feel free to reach out via GitHub or email.

⭐ *If you find this project useful, don’t forget to star the repository!*
