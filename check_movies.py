from app import app, db, Movie

app.app_context().push()

print("Movies in database:")
for m in Movie.query.all():
    has_poster = "YES" if m.poster_url else "NO"
    print(f"  {m.title}: poster_url={m.poster_url}, has_poster={has_poster}")

