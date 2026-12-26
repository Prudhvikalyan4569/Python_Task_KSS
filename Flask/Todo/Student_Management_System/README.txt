STUDENT MANAGEMENT SYSTEM

Run:
  pip install -r requirements.txt
  python server.py

Open http://127.0.0.1:5000

Demo login:
  Username: admin
  Password: admin123

Change ADMIN_USERNAME, ADMIN_PASSWORD and app.secret_key in server.py before public deployment.
The home landing page displays only the Student Management System title. Sidebar navigation opens Home, Add Student, View Students and Dashboard as separate routes.


ANIMATIONS
  The UI uses Motion for JavaScript from the Framer Motion project (Framer Motion's
  animation engine, now distributed as the Motion package). This works with the
  existing Flask + HTML/CSS/JavaScript setup, so a React migration is not needed.
  Motion is loaded from jsDelivr; an internet connection is required for animations.
  If the CDN is unavailable, the app's core pages and CRUD features still work.

  Included effects: login entrance, page transitions, staggered panels/cards,
  floating home illustration, scroll reveal, and subtle navigation/button feedback.
  Reduced-motion preferences are respected.
