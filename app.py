from flask import Flask, jsonify, request, render_template
import pickle
import pandas as pd
import numpy as np

popular_df = pickle.load(open('popular_df.pkl', 'rb'))
pt = pickle.load(open('pt.pkl', 'rb'))
similarity_scores = pickle.load(open('similarity_scores.pkl', 'rb'))
books = pickle.load(open('books.pkl', 'rb'))

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html",
                           book_name = list(popular_df['Book-Title'].values),
                           author=list(popular_df['Book-Author'].values),
                           image=list(popular_df['Image-URL-M'].values),
                           votes=list(popular_df['num_of_ratings'].values),
                           rating=list(popular_df['average_ratings'].values))

@app.route('/recommend')
def recommend_ui():
    return render_template('recommend.html')


@app.route('/recommend_books', methods=['POST'])
def recommend():

    user_input = request.form.get('user_input', '').strip()

    # Check if user entered anything
    if not user_input:
        return render_template('recommend.html', data=[], error="Please enter a book title")

    # Find matching book (case-insensitive)
    matched_books = pt.index[
        pt.index.str.strip().str.lower() == user_input.lower()
    ]

    # Check if book exists in pivot table
    if len(matched_books) == 0:
        return render_template(
            'recommend.html',
            data=[],
            error="Book not found. Please try another book."
        )

    # Get the index of the selected book
    index = np.where(pt.index == matched_books[0])[0][0]

    # Find 4 most similar books
    similar_items = sorted(
        list(enumerate(similarity_scores[index])),
        key=lambda x: x[1],
        reverse=True
    )[1:5]

    data = []

    for i in similar_items:
        item = []

        temp_df = books[books['Book-Title'] == pt.index[i[0]]]

        if not temp_df.empty:
            book = temp_df.drop_duplicates('Book-Title').iloc[0]

            item.extend([
                book['Book-Title'],
                book['Book-Author'],
                book['Image-URL-M']
            ])

            data.append(item)

    print(data)

    return render_template('recommend.html', data=data)


if __name__ == "__main__":
    app.run(debug=True)