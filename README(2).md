<<<<<<< HEAD
🎬 CineMatch - Movie Recommendation System
CineMatch is a content-based movie recommendation web app built with Python and Streamlit. Select a movie from the available collection and the app recommends five similar movies using a precomputed similarity matrix. Movie posters are retrieved from the TMDB API.
✨ Features
- Movie selection: Choose a movie from the searchable dropdown.
- Similar movie recommendations: Get the five closest matches from the similarity matrix.
- Movie posters: Display posters fetched from TMDB.
- Cinematic interface: Dark-themed layout with responsive recommendation columns.
- Cached data: Cache the loaded recommendation models and poster responses to reduce repeated work.
- Error handling: Display useful messages when model files are missing or poster requests fail.
🛠️ Tech Stack
- Python - Application logic
- Streamlit - Web interface
- Pandas and NumPy - Movie data and numerical operations
- Pickle - Loading the saved movie data and similarity matrix
- Requests - Calling the TMDB API
- TMDB API - Fetching movie poster information
📁 Project Structure
Movie-Recommendation-System/
│
├── app.py
├── README.md
├── requirements.txt
├── model/
│   ├── movie_list.pkl
│   └── similarity.pkl
│
└── .streamlit/
    └── secrets.toml
The two .pkl model files must be present in the model/ directory before starting the app.
⚙️ Setup and Installation
1. Clone the repository
git clone <your-repository-url>
cd Movie-Recommendation-System
2. Create and activate a virtual environment (recommended)
Windows:
python -m venv venv
venv\Scripts\activate
macOS / Linux:
python3 -m venv venv
source venv/bin/activate
3. Install dependencies
pip install -r requirements.txt
If the project does not yet have a requirements.txt, create one with:
streamlit
requests
pandas
numpy
Then run pip install -r requirements.txt.
4. Add the model files
Make sure these files exist:
model/movie_list.pkl
model/similarity.pkl
The movie data must contain title and movie_id columns. The similarity matrix must have one row and one column for each movie, in the same order as the movie data.
5. Configure the TMDB API key
Create a .streamlit directory in the project root if it does not already exist. Inside it, create secrets.toml:
TMDB_API_KEY = "YOUR_TMDB_API_KEY"
The app reads the key from Streamlit secrets. It can also read TMDB_API_KEY from an environment variable.

Keep your API key private. Do not commit secrets.toml or publish your API key in source code. Add the following entry to .gitignore:
.streamlit/secrets.toml
venv/
__pycache__/
If no API key is configured, recommendations can still be generated, but poster images will show placeholders.
▶️ Run the App
From the project root, run:
streamlit run app.py
Streamlit will start the application and provide a local URL to open in your browser.
🧠 How It Works
1. The app loads movie_list.pkl and similarity.pkl from the model/ directory.
2. The user selects a movie from the dropdown.
3. The app finds the selected movie's row in the similarity matrix.
4. It sorts the similarity scores in descending order and skips the selected movie itself.
5. It selects the five highest-scoring remaining movies.
6. For each recommendation, it requests the movie details from TMDB and uses the returned poster path to display the poster.
7. Poster responses are cached to avoid making the same request repeatedly during the cache period.
The Streamlit app uses an already generated similarity matrix. It does not train the recommendation model when the app starts.
🧯 Troubleshooting
Problem	What to check
Model file not found	Confirm both .pkl files are inside the model/ directory.
Movie data validation error	Confirm the movie data contains title and movie_id columns.
Similarity matrix size mismatch	Ensure the matrix dimensions match the number of movies and use the same movie order.
Posters are unavailable	Check the TMDB API key and internet connection. A missing poster may also be unavailable from TMDB.
streamlit command not found	Activate the virtual environment and install the dependencies.
🔐 Notes
- Only load pickle files from sources you trust. Pickle files can execute code during loading.
- Keep API credentials out of public repositories.
- Recommendation quality depends on the quality of the movie dataset and the similarity matrix.
Built with Python, Streamlit, and TMDB.
=======
# Movie_recommender_system
A content-based movie recommendation web app built with **Python**, **Pandas**, **scikit-learn**, and **Streamlit**. Select a movie and the application recommends five movies with similar content.
>>>>>>> 3ee6fc0b17897c98b60f0bdf51fa773fd449aed2
