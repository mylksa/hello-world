This project is a Flask-based Python web application that analyzes Spotify Streaming History data to help users understand their listening habits in a more meaningful and engaging way. The application allows users to upload their Spotify streaming history JSON file and automatically generates listening statistics, visualizations, and personality-style insights such as a music horoscope, an MBTI-style listener type, and a mood aura map. By combining data analysis, rule-based logic, and visual presentation, the program transforms raw streaming data into clear and personalized insights, demonstrating how Python and web technologies can be used to build an interactive and user-friendly information tool.

Instructions for Running the Application:

    First Install the required libraries using pip:
    pip install flask pandas numpy matplotlib

Run the Application

    From the project root directory, run:
    python app.py

    You should see output indicating the server is running, such as: 
    Running on http://127.0.0.1:5000/

Open the Application

    Open a web browser and go to:
    http://127.0.0.1:5000/

Using the Application

1. On the home page, click the file upload button and select a Spotify streaming history JSON file.

    I have provided a folder with my own streaming history JSON file that is ready to test.

    If you want to download your own Spotify data, you can go to:
    https://www.spotify.com/account/privacy/

    Request your Extended Streaming History. Spotify will email you a download link when your data is ready. This process can take several days, but in my case the data was delivered within one day.
    
2. Next click the “Analyze my music" button.
    
    The application reads the uploaded JSON file and displays a listening summary, including total plays, total listening time, top artists, listening habits, and a bar chart visualization.

    All of this information is computed directly from the streaming history data in the JSON file, such as play duration, track names, artist names, and timestamps.

3. Next click the "See my music horoscope" button.

    The application assigns a music horoscope and provides a short description.

    This is based on: 
        Your variety score (unique tracks divided by total plays)
        How concentrated your listening is (top tracks share)
        The time of day you listen most

4. Next click the "See my listener type" button.

    The application assigns an MBTI-style listener type along with a description.

    This is based on:
        How exploratory your listening is (variety score)
        How often you replay favorites (top tracks share)
        Your dominant listening time (morning, afternoon, evening, or late night)

5. Next click the "Reveal my aura" button.

    The application generates a mood aura heatmap, along with an aura name and description.

    This is created from:
        Listening timestamps grouped by hour of day and day of week
        The distribution of your listening time across the week
        How concentrated or spread out your listening patterns are
    
    The aura visualization and description reflect how your listening behavior shifts across time.

Technical Requirements

1. User Input

    The application shall allow users to upload a Spotify Streaming History JSON file through a web interface.

    The application shall validate that a file was uploaded and display an error message if no file is provided.

2. File Processing

    The application shall read and parse Spotify Streaming History JSON files using Python and Pandas.

    The application shall support multiple Spotify data formats by normalizing column names (e.g., msPlayed vs ms_played).

3. Data Analysis

    The application shall calculate total plays and total listening time in minutes.

    The application shall identify the user’s top artists based on total listening time.

    The application shall calculate a variety score based on unique tracks divided by total plays.

    The application shall determine the user’s most common listening time of day (morning, afternoon, evening, late night).

    The application shall detect the date range covered by the uploaded streaming history.

4. Visualizations

    The application shall generate a horizontal bar chart showing the user’s top artists using Matplotlib.

    The application shall generate a heatmap representing listening activity by day of week and hour of day.

5. Personality and Insight Generation

    The application shall assign a music horoscope using rule-based logic derived from listening patterns.

    The application shall assign an MBTI-style listener type using variety and replay behavior.

    The application shall assign a mood aura name and description based on listening patterns.

6. Web Application Behavior

    The application shall present results across multiple web pages using Flask and Jinja templates.

    The application shall maintain user data across pages using Flask sessions.

7. Error Handling

    The application shall handle missing or invalid JSON files gracefully.

    The application shall display helpful error messages instead of crashing.

8. Stretch Goal

    The application shall utilize Flask session management and dynamic HTML templating (Jinja) to create a multi-page interactive web experience.

AI Usage and Integration

AI was used throughout this project as a development support tool to assist with design decisions, logic validation, and the refinement of more complex features, while all core functionality was planned, implemented, and iteratively improved by me using concepts learned in ITM352. AI helped break down challenging logic, particularly for the rule-based music horoscope, MBTI-style listener types, and mood aura system. Suggestions generated by AI were carefully reviewed, modified, and reordered to ensure each outcome made sense, avoided overlap, and accurately reflected listening behavior derived from the data.

AI was also used to examine the Spotify streaming history data and identify meaningful features to analyze. This included supporting data analysis with Pandas and NumPy, such as grouping data, calculating variety and replay metrics, processing timestamps into time-of-day categories, and creating statistical visualizations using Matplotlib. Overall, AI served as a guide and reference throughout development, but I made sure to fully understand how each part of the code worked and why it was implemented that way.