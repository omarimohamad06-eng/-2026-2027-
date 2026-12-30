Published grades and quizzes land here as portal.json (created from the teacher app → Publish).
Every student record inside is encrypted with that student's PIN.

How the students' page gets updated:
  1. Teacher app → Publish → "Build & download portal.json" (or "Build & push to GitHub" with a token).
  2. Replace classkit/data/portal.json on the branch served by GitHub Pages.
  3. GitHub Pages rebuilds the site in about a minute; students reload "Mes notes".
