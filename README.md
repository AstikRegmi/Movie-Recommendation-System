# 🎬 Movie Recommendation System

This project is a content-based movie recommendation system built using Natural Language Processing techniques.

It uses movie metadata from TMDB (The Movie Database) and applies **TF-IDF vectorization** on combined textual features such as:

- Overview
- Genres
- Tagline

These columns are merged into a single content feature and transformed into numerical vectors using TF-IDF. Movie similarity is calculated using **Cosine Similarity**, and the top N most similar movies are recommended.

---

## 🔧 Tech Stack

- Python  
- Pandas  
- Scikit-learn  
- TF-IDF Vectorizer  
- Cosine Similarity  
- FastAPI (Backend API)  
- Streamlit (Frontend UI)  
- TMDB API (for posters & metadata)

---

## 🚀 Features

- Search movies by title  
- Content-based recommendations  
- Similar movies using TF-IDF similarity 
- Movie posters and details fetched via TMDB API  

---

## 📌 How It Works

1. Combine textual columns (overview + genres + tagline)  
2. Preprocess text (lowercasing, stopword removal, lemmatization)  
3. Convert text into vectors using TF-IDF  
4. Compute cosine similarity between movie vectors  
5. Return top similar movies based on similarity score  
